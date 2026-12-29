"""
Tests for the Engineering Research Agent tools.
"""

from datetime import date, timedelta
from unittest.mock import patch

from tools.amfi_nav import (
    NAVRecord,
    parse_amfi_historical_nav,
    parse_amfi_latest_nav,
    search_amfi_scheme,
)
from tools.web_search import web_search


def test_web_search_returns_results():
    """
    Verify that Tavily returns a structured search response.
    """

    response = web_search(
        query="FastAPI performance optimisation techniques",
        max_results=3
    )

    assert "error" not in response, response.get("error")
    assert "results" in response
    assert isinstance(response["results"], list)

    print(f"Search results received: {len(response['results'])}")

    for result in response["results"]:
        print(f"Title: {result['title']}")
        print(f"URL: {result['url']}")


from tools.fetch_webpage import is_safe_url


def test_url_validation():
    """Verify that only safe public HTTP/HTTPS URLs are accepted."""

    # Valid public URLs
    assert is_safe_url("https://www.python.org")
    assert is_safe_url("https://fastapi.tiangolo.com")

    # Invalid or restricted URLs
    assert not is_safe_url("http://localhost")
    assert not is_safe_url("http://127.0.0.1")
    assert not is_safe_url("http://192.168.1.1")
    assert not is_safe_url("ftp://example.com")
    assert not is_safe_url("")


def test_webpage_fetch_rejects_localhost():
    """Verify that localhost is rejected before an HTTP request."""

    from tools.fetch_webpage import fetch_webpage

    response = fetch_webpage("http://localhost:8000")

    assert "error" in response
    assert "restricted" in response["error"].lower()



def test_fetch_public_webpage():
    """Verify that webpage content can be fetched and extracted."""

    from tools.fetch_webpage import fetch_webpage

    response = fetch_webpage("https://fastapi.tiangolo.com/")

    assert "error" not in response, response.get("error")
    assert response["title"]
    assert response["content"]
    assert response["content_length"] > 0

    print(f"\nPage title: {response['title']}")
    print(f"Extracted characters: {response['content_length']}")
    print(f"Content preview: {response['content'][:300]}")


from tools.calculate_metrics import (
    calculate_absolute_return,
    calculate_cagr,
    calculate_cagr_from_dates,
    calculate_fund_performance,
    calculate_fund_performance_for_period,
    calculate_metrics,
    select_nav_records,
)


def test_latency_reduction():
    """Verify percentage reduction in API latency."""

    result = calculate_metrics(
        metric="API Latency",
        baseline=800,
        improved=320
    )

    assert result["absolute_change"] == 480
    assert result["percentage_change"] == 60.0


def test_no_improvement():
    """Verify calculation when the value remains unchanged."""

    result = calculate_metrics(
        metric="API Latency",
        baseline=500,
        improved=500
    )

    assert result["percentage_change"] == 0.0


def test_invalid_baseline():
    """Verify that zero baseline is rejected."""

    result = calculate_metrics(
        metric="API Latency",
        baseline=0,
        improved=100
    )

    assert "error" in result


def test_negative_improved_value():
    """Verify that negative measurements are rejected."""

    result = calculate_metrics(
        metric="API Latency",
        baseline=500,
        improved=-100
    )

    assert "error" in result


def test_parse_amfi_historical_nav():
    """Verify parsing of valid AMFI NAV records."""

    sample_data = """
Scheme Code;Scheme Name;Plan;Option;ISIN Growth;ISIN Div Reinvestment;Net Asset Value;Date

Open Ended Schemes (Equity Scheme - Multi Cap Fund)

HDFC Mutual Fund
149366;HDFC Multi Cap Fund;Regular Plan;Growth Option;INF179KC1BV9;;19.352;01-Dec-2026
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.475;01-Dec-2026
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.308;02-Dec-2026
"""

    records = parse_amfi_historical_nav(sample_data)

    assert len(records) == 3

    assert records[0].scheme_code == 149366
    assert records[0].scheme_name == "HDFC Multi Cap Fund"
    assert records[0].plan == "Regular Plan"
    assert records[0].nav == 19.352
    assert records[0].nav_date == date(2026, 12, 1)

    assert records[1].scheme_code == 149368
    assert records[1].plan == "Direct Plan"
    assert records[1].nav == 20.475


def test_parse_amfi_historical_nav_ignores_invalid_rows():
    """Verify that malformed records are skipped."""

    sample_data = """
HDFC Mutual Fund
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.475;01-Dec-2026
Invalid;Record;With;Wrong;Data
"""

    records = parse_amfi_historical_nav(sample_data)

    assert len(records) == 1
    assert records[0].scheme_code == 149368


def test_parse_amfi_historical_nav_sorts_records():
    """Verify chronological sorting within each scheme."""

    sample_data = """
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.436;07-Dec-2026
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.475;01-Dec-2026
"""

    records = parse_amfi_historical_nav(sample_data)

    assert records[0].nav_date == date(2026, 12, 1)
    assert records[1].nav_date == date(2026, 12, 7)

def test_direct_growth_classification():
    """Verify Direct Growth classification."""
    record = NAVRecord(
        103490, "Quantum Value Fund",
        "Direct Plan", "Growth Option",
        "INF000000001", "", 132.93, date(2026, 12, 1)
    )
    assert record.comparison_category == "Direct Growth"


def test_direct_idcw_classification():
    """Verify Direct IDCW classification."""
    record = NAVRecord(
        103491, "Quantum Value Fund",
        "Direct Plan", "Monthly IDCW",
        "INF000000002", "", 120.00, date(2026, 12, 1)
    )
    assert record.comparison_category == "Direct IDCW"


def test_regular_growth_classification():
    """Verify Regular Growth classification."""
    record = NAVRecord(
        141068, "Quantum Value Fund",
        "Regular Plan", "Growth Option",
        "INF000000003", "", 120.00, date(2026, 12, 1)
    )
    assert record.comparison_category == "Regular Growth"


def test_regular_idcw_classification():
    """Verify Regular IDCW classification."""
    record = NAVRecord(
        141069, "Quantum Value Fund",
        "Regular Plan", "Quarterly IDCW",
        "INF000000004", "", 110.00, date(2026, 12, 1)
    )
    assert record.comparison_category == "Regular IDCW"


def test_unclaimed_plan_excluded():
    """Verify unclaimed redemption plans are excluded."""
    record = NAVRecord(
        139388, "Invesco India Liquid Fund",
        "Unclaimed Redemption Plan",
        "Growth",
        "", "", 1000.00, date(2026, 12, 1)
    )
    assert record.comparison_category == "Other"

def test_absolute_return_positive():
    """Verify positive absolute return."""
    result = calculate_absolute_return(100, 150)

    assert result["absolute_return_percentage"] == 50.0


def test_absolute_return_negative():
    """Verify negative absolute return."""
    result = calculate_absolute_return(100, 80)

    assert result["absolute_return_percentage"] == -20.0


def test_absolute_return_no_change():
    """Verify zero return when NAV remains unchanged."""
    result = calculate_absolute_return(100, 100)

    assert result["absolute_return_percentage"] == 0.0


def test_absolute_return_invalid_starting_nav():
    """Verify starting NAV must be positive."""
    result = calculate_absolute_return(0, 150)

    assert "error" in result


def test_absolute_return_negative_ending_nav():
    """Verify negative ending NAV is rejected."""
    result = calculate_absolute_return(100, -10)

    assert "error" in result


def test_cagr_positive_return():
    """Verify CAGR for a positive investment return."""
    result = calculate_cagr(100, 150, 5)

    assert result["cagr_percentage"] == 8.45


def test_cagr_negative_return():
    """Verify CAGR for a declining investment."""
    result = calculate_cagr(100, 80, 5)

    assert result["cagr_percentage"] == -4.36


def test_cagr_no_change():
    """Verify CAGR when NAV remains unchanged."""
    result = calculate_cagr(100, 100, 5)

    assert result["cagr_percentage"] == 0.0


def test_cagr_invalid_starting_nav():
    """Verify starting NAV must be positive."""
    result = calculate_cagr(0, 150, 5)

    assert "error" in result


def test_cagr_invalid_ending_nav():
    """Verify ending NAV must be positive."""
    result = calculate_cagr(100, 0, 5)

    assert "error" in result


def test_cagr_invalid_period():
    """Verify investment period must be positive."""
    result = calculate_cagr(100, 150, 0)

    assert "error" in result

def test_cagr_from_dates_positive_return():
    """Verify CAGR using actual dates."""
    result = calculate_cagr_from_dates(
        100, 150,
        date(2021, 1, 1),
        date(2026, 1, 1)
    )

    assert result["elapsed_days"] == 1826
    assert result["cagr_percentage"] == 8.45


def test_cagr_from_dates_negative_return():
    """Verify CAGR for a declining investment."""
    result = calculate_cagr_from_dates(
        100, 80,
        date(2021, 1, 1),
        date(2026, 1, 1)
    )

    assert result["cagr_percentage"] == -4.37


def test_cagr_from_dates_invalid_starting_nav():
    """Verify starting NAV must be positive."""
    result = calculate_cagr_from_dates(
        0, 150,
        date(2021, 1, 1),
        date(2026, 1, 1)
    )

    assert "error" in result


def test_cagr_from_dates_invalid_ending_nav():
    """Verify ending NAV must be positive."""
    result = calculate_cagr_from_dates(
        100, 0,
        date(2021, 1, 1),
        date(2026, 1, 1)
    )

    assert "error" in result


def test_cagr_from_dates_same_date():
    """Verify identical dates are rejected."""
    result = calculate_cagr_from_dates(
        100, 150,
        date(2026, 1, 1),
        date(2026, 1, 1)
    )

    assert "error" in result


def test_cagr_from_dates_reversed_dates():
    """Verify reversed dates are rejected."""
    result = calculate_cagr_from_dates(
        100, 150,
        date(2026, 1, 1),
        date(2021, 1, 1)
    )

    assert "error" in result

def test_fund_performance_calculation():
    """Verify complete fund performance calculation."""

    start_record = NAVRecord(
        103490, "Quantum Value Fund",
        "Direct Plan", "Growth Option",
        "INF000000001", "", 100.0, date(2021, 1, 1)
    )

    end_record = NAVRecord(
        103490, "Quantum Value Fund",
        "Direct Plan", "Growth Option",
        "INF000000001", "", 150.0, date(2026, 1, 1)
    )

    result = calculate_fund_performance(start_record, end_record)

    assert result["scheme_name"] == "Quantum Value Fund"
    assert result["category"] == "Direct Growth"
    assert result["absolute_return_percentage"] == 50.0
    assert result["cagr_percentage"] == 8.45


def test_fund_performance_different_scheme_codes():
    """Verify different scheme codes are rejected."""

    start_record = NAVRecord(
        103490, "Quantum Value Fund",
        "Direct Plan", "Growth Option",
        "", "", 100.0, date(2021, 1, 1)
    )

    end_record = NAVRecord(
        141068, "Quantum Value Fund",
        "Direct Plan", "Growth Option",
        "", "", 150.0, date(2026, 1, 1)
    )

    result = calculate_fund_performance(start_record, end_record)

    assert "error" in result


def test_fund_performance_different_categories():
    """Verify different comparison categories are rejected."""

    start_record = NAVRecord(
        103490, "Quantum Value Fund",
        "Direct Plan", "Growth Option",
        "", "", 100.0, date(2021, 1, 1)
    )

    end_record = NAVRecord(
        103490, "Quantum Value Fund",
        "Regular Plan", "Growth Option",
        "", "", 150.0, date(2026, 1, 1)
    )

    result = calculate_fund_performance(start_record, end_record)

    assert "error" in result

def test_select_nav_records():
    """Verify correct starting and ending NAV selection."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2021, 1, 5)
        ),
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 120.0, date(2023, 1, 5)
        ),
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 150.0, date(2026, 1, 5)
        )
    ]

    start, end = select_nav_records(
        records, 103490, "Direct Growth",
        date(2021, 1, 1), date(2026, 1, 10)
    )

    assert start.nav_date == date(2021, 1, 5)
    assert end.nav_date == date(2026, 1, 5)
    assert start.nav == 100.0
    assert end.nav == 150.0


def test_select_nav_records_wrong_scheme():
    """Verify that an unknown scheme code is rejected."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2021, 1, 5)
        )
    ]

    result = select_nav_records(
        records, 999999, "Direct Growth",
        date(2021, 1, 1), date(2026, 1, 1)
    )

    assert "error" in result


def test_select_nav_records_wrong_category():
    """Verify that a mismatched category is rejected."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2021, 1, 5)
        )
    ]

    result = select_nav_records(
        records, 103490, "Regular Growth",
        date(2021, 1, 1), date(2026, 1, 1)
    )

    assert "error" in result


def test_select_nav_records_no_data_in_period():
    """Verify that records outside the requested period are rejected."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2020, 1, 5)
        )
    ]

    result = select_nav_records(
        records, 103490, "Direct Growth",
        date(2021, 1, 1), date(2026, 1, 1)
    )

    assert "error" in result

def test_select_nav_records_single_observation():
    """Verify that a single NAV observation is insufficient."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2021, 1, 5)
        )
    ]

    result = select_nav_records(
        records, 103490, "Direct Growth",
        date(2021, 1, 1), date(2026, 1, 1)
    )

    assert "error" in result

def test_fund_performance_for_period():
    """Verify end-to-end historical performance calculation."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2021, 1, 5)
        ),
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 150.0, date(2026, 1, 5)
        )
    ]

    result = calculate_fund_performance_for_period(
        records,
        103490,
        "Direct Growth",
        date(2021, 1, 1),
        date(2026, 1, 10)
    )

    assert result["scheme_name"] == "Quantum Value Fund"
    assert result["category"] == "Direct Growth"
    assert result["absolute_return_percentage"] == 50.0
    assert result["cagr_percentage"] == 8.45


def test_fund_performance_for_period_no_matching_scheme():
    """Verify missing scheme returns an error."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2021, 1, 5)
        )
    ]

    result = calculate_fund_performance_for_period(
        records,
        999999,
        "Direct Growth",
        date(2021, 1, 1),
        date(2026, 1, 10)
    )

    assert "error" in result

def test_fund_performance_short_period_warning():
    """Verify CAGR warning for a period shorter than one year."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2026, 1, 1)
        ),
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 105.0, date(2026, 6, 1)
        )
    ]

    result = calculate_fund_performance_for_period(
        records, 103490, "Direct Growth",
        date(2026, 1, 1), date(2026, 6, 1)
    )

    assert result["cagr_reliable"] is False
    assert result["cagr_warning"] is not None
    assert result["period_days"] == 151


def test_fund_performance_long_period_no_warning():
    """Verify CAGR reporting for a period longer than one year."""

    records = [
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 100.0, date(2024, 1, 1)
        ),
        NAVRecord(
            103490, "Quantum Value Fund",
            "Direct Plan", "Growth Option",
            "", "", 120.0, date(2026, 1, 1)
        )
    ]

    result = calculate_fund_performance_for_period(
        records, 103490, "Direct Growth",
        date(2024, 1, 1), date(2026, 1, 1)
    )

    assert result["cagr_reliable"] is True
    assert result["cagr_warning"] is None
    assert result["period_days"] == 731

def test_parse_amfi_latest_nav_maps_fields_correctly():
    """Verify that the latest NAV parser maps AMFI columns correctly."""

    sample_data = (
        "Scheme Code;ISIN Div Payout/ ISIN Growth;"
        "ISIN Div Reinvestment;Scheme Name;Plan;Option;"
        "Net Asset Value;Date\n"
        "148921;INF209KB1Y49;-;"
        "Aditya Birla Sun Life Multi-Cap Fund;"
        "Direct Plan;GROWTH;23.60;01-Dec-2026"
    )

    records = parse_amfi_latest_nav(sample_data)

    assert len(records) == 1

    record = records[0]

    assert record.scheme_code == 148921
    assert record.scheme_name == "Aditya Birla Sun Life Multi-Cap Fund"
    assert record.plan == "Direct Plan"
    assert record.option == "GROWTH"
    assert record.isin_growth == "INF209KB1Y49"
    assert record.isin_div_reinvestment == "-"
    assert record.nav == 23.60
    assert record.nav_date == date(2026, 12, 1)

def test_search_amfi_scheme_handles_future_dated_nav():
    """
    Verify that a future-dated NAV does not cause scheme discovery
    to fail or get presented as a current NAV.
    """

    # Generate a date two days ahead of the test execution date.
    future_date = date.today() + timedelta(days=2)

    # Simulate an AMFI catalogue containing a future-dated NAV.
    sample_data = (
        "120389;INF846K01CX4;-;"
        "Axis Liquid Fund;Direct Plan;Growth Option;"
        f"3219.724;{future_date.strftime('%d-%b-%Y')}"
    )

    with patch("tools.amfi_nav.httpx.get") as mock_get:

        mock_get.return_value.text = sample_data
        mock_get.return_value.headers = {
            "content-type": "text/plain"
        }
        mock_get.return_value.raise_for_status.return_value = None

        result = search_amfi_scheme(
            fund_name="Axis Liquid Fund",
            plan="Direct",
            option="Growth"
        )

    assert len(result) == 1

    scheme = result[0]

    # Scheme identity must remain available.
    assert scheme["scheme_code"] == 120389
    assert scheme["scheme_name"] == "Axis Liquid Fund"

    # A future-dated NAV must not be presented as current.
    assert scheme["nav"] is None
    assert scheme["nav_date"] == future_date.isoformat()
    assert scheme["nav_date_warning"] is not None
