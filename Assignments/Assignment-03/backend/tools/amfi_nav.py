"""
Tool 4: AMFI Historical NAV Data

Purpose:
    Parse historical mutual fund NAV data published by AMFI.

Data source:
    Association of Mutual Funds in India (AMFI).

Expected input:
    Semicolon-delimited historical NAV text.

Expected fields:
    Scheme Code
    Scheme Name
    Plan
    Option
    ISIN Div Payout / ISIN Growth
    ISIN Div Reinvestment
    Net Asset Value
    Date

Responsibilities:
    1. Parse AMFI NAV records.
    2. Ignore descriptive heading lines.
    3. Convert NAV and date fields into appropriate types.
    4. Support filtering by scheme code.
    5. Return chronologically ordered NAV observations.
"""


from dataclasses import dataclass
from datetime import date

import httpx

# ---------------------------------------------------------
# NAV DATA MODEL
# ---------------------------------------------------------

@dataclass
class NAVRecord:
    """
    Represents one mutual fund NAV observation.

    Each record corresponds to one scheme variant
    on one particular NAV date.
    """

    scheme_code: int
    scheme_name: str
    plan: str
    option: str
    isin_growth: str
    isin_div_reinvestment: str
    nav: float
    nav_date: date


    @property
    def comparison_category(self) -> str:
        """
        Classify the NAV record for mutual fund comparisons.

        Returns one of:
            Direct Growth
            Direct IDCW
            Regular Growth
            Regular IDCW
            Other
        """

        plan = self.plan.strip().lower()
        option = self.option.strip().lower()

        if plan not in {"direct plan", "regular plan"}:
            return "Other"

        if "growth" in option:
            return f"{self.plan.strip().replace(' Plan', '')} Growth"

        if "idcw" in option or "dividend" in option:
            return f"{self.plan.strip().replace(' Plan', '')} IDCW"

        return "Other"

# ---------------------------------------------------------
# AMFI NAV PARSER
# ---------------------------------------------------------

def parse_amfi_nav(text: str) -> list[NAVRecord]:
    """
    Parse AMFI historical NAV text into structured records.

    Args:
        text: Raw semicolon-delimited AMFI NAV content.

    Returns:
        List of NAVRecord objects.

    Note:
        AMFI files contain descriptive headings between
        groups of NAV records. We skip those lines and
        process only valid eight-field records.
    """

    records = []

    # Process the file one line at a time.
    for line in text.splitlines():

        # Ignore empty lines and whitespace.
        line = line.strip()

        if not line:
            continue

        # Split the record using AMFI's semicolon delimiter.
        fields = line.split(";")

        # A valid NAV record must contain exactly 8 fields.
        if len(fields) != 8:
            continue

        try:
            # Convert individual fields into appropriate types.
            record = NAVRecord(
                scheme_code=int(fields[0].strip()),
                scheme_name=fields[1].strip(),
                plan=fields[2].strip(),
                option=fields[3].strip(),
                isin_growth=fields[4].strip(),
                isin_div_reinvestment=fields[5].strip(),
                nav=float(fields[6].strip()),
                nav_date=date.strptime(
                    fields[7].strip(),
                    "%d-%b-%Y"
                )
            )

            records.append(record)

        except (ValueError, TypeError):
            # Ignore malformed rows instead of stopping
            # the entire file from being processed.
            continue

    # Return records sorted by scheme code and NAV date.
    return sorted(
        records,
        key=lambda record: (record.scheme_code, record.nav_date)
    )

def fetch_amfi_nav_history(
    start_date: date,
    end_date: date
) -> str:
    """
    Download historical NAV data from the AMFI portal.

    Args:
        start_date: Beginning of the requested date range.
        end_date: End of the requested date range.

    Returns:
        Raw semicolon-separated NAV data as text.

    Raises:
        ValueError: If the date range is invalid.
        httpx.HTTPError: If the download request fails.
    """

    # Validate the requested date range.
    if start_date > end_date:
        raise ValueError("Start date cannot be after end date.")

    # AMFI historical NAV download endpoint.
    url = (
        "https://portal.amfiindia.com/"
        "DownloadNAVHistoryReport_Po.aspx"
    )

    # AMFI expects dates in DD-Mon-YYYY format.
    params = {
        "frmdt": start_date.strftime("%d-%b-%Y"),
        "todt": end_date.strftime("%d-%b-%Y"),
    }

    # Download the historical NAV data.
    response = httpx.get(
        url,
        params=params,
        timeout=60.0,
        follow_redirects=True,
    )

    # Raise an exception for HTTP errors.
    response.raise_for_status()

    # Return the raw response for parsing.
    return response.text