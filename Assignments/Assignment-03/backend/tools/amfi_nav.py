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

def parse_amfi_historical_nav(text: str) -> list[NAVRecord]:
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

def parse_amfi_latest_nav(text: str) -> list[NAVRecord]:
    """
    Parse AMFI's latest NAV catalogue.

    Latest NAV column order:
    Scheme Code; ISIN Growth; ISIN Div Reinvestment;
    Scheme Name; Plan; Option; NAV; Date
    """

    records = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        fields = line.split(";")

        if len(fields) != 8:
            continue

        try:
            record = NAVRecord(
                scheme_code=int(fields[0].strip()),
                scheme_name=fields[3].strip(),
                plan=fields[4].strip(),
                option=fields[5].strip(),
                isin_growth=fields[1].strip(),
                isin_div_reinvestment=fields[2].strip(),
                nav=float(fields[6].strip()),
                nav_date=date.strptime(
                    fields[7].strip(),
                    "%d-%b-%Y"
                )
            )

            records.append(record)

        except (ValueError, TypeError):
            continue

    return sorted(
        records,
        key=lambda record: (record.scheme_code, record.nav_date)
    )

def search_amfi_scheme(
    fund_name: str,
    plan: str,
    option: str
) -> list[dict]:
    """
    Search the AMFI scheme catalogue for matching mutual funds.

    Args:
        fund_name: Full or partial mutual fund scheme name.
        plan: Direct Plan or Regular Plan.
        option: Growth or IDCW.

    Returns:
        List of matching scheme details, including scheme code and ISIN.
    """

    # Validate user inputs.
    if not fund_name.strip():
        raise ValueError("Fund name cannot be empty.")

    if plan.lower() not in {"direct", "regular"}:
        raise ValueError("Plan must be Direct or Regular.")

    if option.lower() not in {"growth", "idcw"}:
        raise ValueError("Option must be Growth or IDCW.")

    # Download the latest AMFI scheme catalogue.
    response = httpx.get(
        "https://portal.amfiindia.com/spages/NAVAll.txt",
        timeout=60.0,
    )

    response.raise_for_status()

    if "text/plain" not in response.headers.get(
        "content-type", ""
    ).lower():
        raise RuntimeError(
            "AMFI returned an unexpected scheme catalogue response."
        )

    records = parse_amfi_latest_nav(response.text)

    # Normalise the requested search criteria.
    search_name = fund_name.strip().lower()
    requested_plan = plan.strip().lower()
    requested_option = option.strip().lower()

    matches = []

    for record in records:

        # Match fund name, plan and option.
        if (
            search_name in record.scheme_name.lower()
            and requested_plan in record.plan.lower()
            and requested_option in record.option.lower()
        ):
            matches.append({
                "scheme_code": record.scheme_code,
                "scheme_name": record.scheme_name,
                "plan": record.plan,
                "option": record.option,
                "isin_growth": record.isin_growth,
                "isin_div_reinvestment": record.isin_div_reinvestment,

                # Do not present a future-dated NAV as current.
                "nav": (
                    record.nav
                    if record.nav_date <= date.today()
                    else None
                ),

                "nav_date": record.nav_date.isoformat(),

                # Flag the date discrepancy for the agent and user.
                "nav_date_warning": (
                    "AMFI returned a future-dated NAV. "
                    "Verify before treating it as current."
                    if record.nav_date > date.today()
                    else None
                )
            })

    return matches

def fetch_amfi_nav_history(
    start_date: date,
    end_date: date
) -> str:
    """
    Download historical NAV data from AMFI.

    Supports a maximum date range of 90 calendar days
    per request.

    Args:
        start_date: Beginning of the requested date range.
        end_date: End of the requested date range.

    Returns:
        Raw semicolon-separated NAV data.

    Raises:
        ValueError: If the date range is invalid or exceeds 90 days.
        httpx.HTTPError: If the download request fails.
        RuntimeError: If AMFI returns an unexpected response.
    """

    # Validate the requested date range.
    if start_date > end_date:
        raise ValueError("Start date cannot be after end date.")

    if (end_date - start_date).days > 89:
        raise ValueError(
            "AMFI historical NAV download supports a maximum "
            "period of 90 calendar days per request."
        )

    url = (
        "https://portal.amfiindia.com/"
        "DownloadNAVHistoryReport_Po.aspx"
    )

    params = {
        "frmdt": start_date.strftime("%d-%b-%Y"),
        "todt": end_date.strftime("%d-%b-%Y"),
    }

    headers = {
        "Referer": "https://www.amfiindia.com/net-asset-value/nav-download",
        "User-Agent": "Mozilla/5.0",
    }

    # Download historical NAV data.
    response = httpx.get(
        url,
        params=params,
        headers=headers,
        timeout=60.0,
        follow_redirects=True,
    )

    response.raise_for_status()

    # Validate that AMFI returned text data, not an HTML page.
    content_type = response.headers.get("content-type", "")

    if "text/plain" not in content_type.lower():
        raise RuntimeError(
            "AMFI returned an unexpected response. "
            f"Content-Type: {content_type}. "
            f"Final URL: {response.url}"
        )

    return response.text