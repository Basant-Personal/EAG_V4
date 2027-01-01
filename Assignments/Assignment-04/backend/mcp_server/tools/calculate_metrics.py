"""
Tool 3: Engineering Metrics Calculator

Purpose:
    Perform deterministic engineering calculations.

Why a Python tool?
    LLMs can make arithmetic mistakes. By delegating calculations
    to Python, we get consistent and reproducible results.
"""
from datetime import date

from mcp_server.tools.amfi_nav import NAVRecord


def calculate_absolute_return(
    starting_nav: float,
    ending_nav: float
) -> dict:
    """
    Calculate the absolute return of a mutual fund.

    Args:
        starting_nav: NAV at the beginning of the period.
        ending_nav: NAV at the end of the period.

    Returns:
        Dictionary containing starting NAV, ending NAV,
        and absolute return percentage.
    """

    # STEP 1: Validate inputs.
    if starting_nav <= 0:
        return {"error": "Starting NAV must be greater than zero."}

    if ending_nav < 0:
        return {"error": "Ending NAV cannot be negative."}

    # STEP 2: Calculate absolute return.
    absolute_return = (
        (ending_nav - starting_nav) / starting_nav
    ) * 100

    # STEP 3: Return structured results.
    return {
        "starting_nav": starting_nav,
        "ending_nav": ending_nav,
        "absolute_return_percentage": round(absolute_return, 2)
    }

def calculate_cagr(
    starting_nav: float,
    ending_nav: float,
    years: float
) -> dict:
    """
    Calculate the Compound Annual Growth Rate (CAGR).

    Args:
        starting_nav: NAV at the beginning of the period.
        ending_nav: NAV at the end of the period.
        years: Investment period in years.

    Returns:
        Dictionary containing NAV values, period,
        and CAGR percentage.
    """

    # STEP 1: Validate inputs.
    if starting_nav <= 0:
        return {"error": "Starting NAV must be greater than zero."}

    if ending_nav <= 0:
        return {"error": "Ending NAV must be greater than zero."}

    if years <= 0:
        return {"error": "Investment period must be greater than zero."}

    # STEP 2: Calculate CAGR.
    cagr = (
        (ending_nav / starting_nav) ** (1 / years) - 1
    ) * 100

    # STEP 3: Return structured results.
    return {
        "starting_nav": starting_nav,
        "ending_nav": ending_nav,
        "years": years,
        "cagr_percentage": round(cagr, 2)
    }

def calculate_cagr_from_dates(
    starting_nav: float,
    ending_nav: float,
    start_date: date,
    end_date: date
) -> dict:
    """
    Calculate CAGR using actual NAV observation dates.

    Args:
        starting_nav: NAV at the beginning of the period.
        ending_nav: NAV at the end of the period.
        start_date: Date of the starting NAV.
        end_date: Date of the ending NAV.

    Returns:
        Dictionary containing NAV values, dates,
        elapsed days, and CAGR percentage.
    """

    # STEP 1: Validate NAV values.
    if starting_nav <= 0:
        return {"error": "Starting NAV must be greater than zero."}

    if ending_nav <= 0:
        return {"error": "Ending NAV must be greater than zero."}

    # STEP 2: Validate dates.
    if end_date <= start_date:
        return {"error": "End date must be after start date."}

    # STEP 3: Calculate elapsed time.
    elapsed_days = (end_date - start_date).days
    years = elapsed_days / 365.25

    # STEP 4: Calculate CAGR.
    cagr = (
        (ending_nav / starting_nav) ** (1 / years) - 1
    ) * 100

    # STEP 5: Return structured results.
    return {
        "starting_nav": starting_nav,
        "ending_nav": ending_nav,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "elapsed_days": elapsed_days,
        "cagr_percentage": round(cagr, 2)
    }
    
def calculate_metrics(
    metric: str,
    baseline: float,
    improved: float
) -> dict:
    """
    Calculate the percentage improvement or reduction.

    Args:
        metric: Name of the metric being measured.
        baseline: Original measurement.
        improved: New measurement.

    Returns:
        Dictionary containing the absolute and percentage change.
    """

    # STEP 1: Validate the inputs.
    if not metric or not metric.strip():
        return {"error": "Metric name cannot be empty."}

    if baseline <= 0:
        return {"error": "Baseline must be greater than zero."}

    if improved < 0:
        return {"error": "Improved value cannot be negative."}

    # STEP 2: Calculate the absolute difference.
    absolute_change = baseline - improved

    # STEP 3: Calculate percentage reduction.
    percentage_change = (absolute_change / baseline) * 100

    # STEP 4: Return structured results.
    return {
        "metric": metric,
        "baseline": baseline,
        "improved": improved,
        "absolute_change": round(absolute_change, 2),
        "percentage_change": round(percentage_change, 2)
    }

def calculate_fund_performance(
    start_record: NAVRecord,
    end_record: NAVRecord
) -> dict:
    """
    Calculate mutual fund performance using two AMFI NAV records.

    Both records must belong to the same scheme and
    comparison category.

    Args:
        start_record: NAVRecord containing starting NAV.
        end_record: NAVRecord containing ending NAV.

    Returns:
        Dictionary containing scheme details,
        absolute return, and CAGR.
    """

    # STEP 1: Validate scheme identity.
    if start_record.scheme_code != end_record.scheme_code:
        return {"error": "Both records must belong to the same scheme code."}

    # STEP 2: Validate comparison category.
    if start_record.comparison_category != end_record.comparison_category:
        return {"error": "Both records must belong to the same comparison category."}

    if start_record.comparison_category == "Other":
        return {"error": "Scheme category is not eligible for comparison."}

    # STEP 3: Calculate absolute return.
    absolute_result = calculate_absolute_return(
        start_record.nav,
        end_record.nav
    )

    # STEP 4: Calculate CAGR using actual dates.
    cagr_result = calculate_cagr_from_dates(
        start_record.nav,
        end_record.nav,
        start_record.nav_date,
        end_record.nav_date
    )

    # STEP 5: Propagate any calculation errors.
    if "error" in absolute_result:
        return absolute_result

    if "error" in cagr_result:
        return cagr_result

    # STEP 6: Determine whether CAGR is suitable for reporting.
    period_days = cagr_result["elapsed_days"]
    cagr_reliable = period_days >= 365

    # STEP 7: Return consolidated performance.
    return {
        "scheme_name": start_record.scheme_name,
        "scheme_code": start_record.scheme_code,
        "category": start_record.comparison_category,
        "starting_nav": start_record.nav,
        "ending_nav": end_record.nav,
        "start_date": start_record.nav_date.isoformat(),
        "end_date": end_record.nav_date.isoformat(),
        "elapsed_days": period_days,
        "period_days": period_days,
        "absolute_return_percentage":
            absolute_result["absolute_return_percentage"],
        "cagr_percentage": cagr_result["cagr_percentage"],
        "cagr_reliable": cagr_reliable,
        "cagr_warning": (
            None if cagr_reliable
            else "Period is less than one year. CAGR may not be meaningful."
        )
    }

def select_nav_records(
    records: list[NAVRecord],
    scheme_code: int,
    category: str,
    start_date: date,
    end_date: date
) -> tuple[NAVRecord, NAVRecord] | dict:
    
    """
    Select starting and ending NAV records for a scheme.

    Selects:
        - Earliest NAV on or after start_date.
        - Latest NAV on or before end_date.

    Both records must belong to the requested scheme
    and comparison category.
    """

    # STEP 1: Validate requested date range.
    if start_date >= end_date:
        return {"error": "End date must be after start date."}

    # STEP 2: Validate requested category.
    valid_categories = {
        "Direct Growth",
        "Direct IDCW",
        "Regular Growth",
        "Regular IDCW"
    }

    if category not in valid_categories:
        return {"error": "Invalid comparison category."}

    # STEP 3: Filter matching scheme records.
    matching_records = [
        record for record in records
        if record.scheme_code == scheme_code
        and record.comparison_category == category
    ]

    if not matching_records:
        return {"error": "No matching NAV records found."}

    # STEP 4: Select records within requested dates.
    period_records = [
        record for record in matching_records
        if start_date <= record.nav_date <= end_date
    ]

    if not period_records:
        return {"error": "No NAV records found in the requested period."}

    # STEP 5: Sort chronologically.
    period_records.sort(key=lambda record: record.nav_date)

    starting_record = period_records[0]
    ending_record = period_records[-1]

    # STEP 6: Ensure two distinct observations exist.
    if starting_record.nav_date == ending_record.nav_date:
        return {"error": "Insufficient NAV history for the requested period."}

    return starting_record, ending_record

def calculate_fund_performance_for_period(
    records: list[NAVRecord],
    scheme_code: int,
    category: str,
    start_date: date,
    end_date: date
) -> dict:
    """
    Calculate mutual fund performance for a requested period.

    Automatically selects the appropriate historical NAV
    records and calculates absolute return and CAGR.

    Args:
        records: Collection of historical AMFI NAV records.
        scheme_code: AMFI scheme code.
        category: Requested comparison category.
        start_date: Requested beginning date.
        end_date: Requested ending date.

    Returns:
        Consolidated mutual fund performance results.
    """

    # STEP 1: Select the appropriate historical NAV records.
    selected_records = select_nav_records(
        records,
        scheme_code,
        category,
        start_date,
        end_date
    )

    # STEP 2: Check whether NAV selection was successful.
    if isinstance(selected_records, dict):
        return selected_records

    starting_record, ending_record = selected_records

    # STEP 3: Calculate fund performance.
    return calculate_fund_performance(
        starting_record,
        ending_record
    )