"""
Tests for the Engineering Research Agent tools.
"""

from datetime import date

from tools.amfi_nav import NAVRecord, parse_amfi_nav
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


from tools.calculate_metrics import calculate_metrics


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


def test_parse_amfi_nav():
    """Verify parsing of valid AMFI NAV records."""

    sample_data = """
Scheme Code;Scheme Name;Plan;Option;ISIN Growth;ISIN Div Reinvestment;Net Asset Value;Date

Open Ended Schemes (Equity Scheme - Multi Cap Fund)

HDFC Mutual Fund
149366;HDFC Multi Cap Fund;Regular Plan;Growth Option;INF179KC1BV9;;19.352;01-Dec-2026
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.475;01-Dec-2026
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.308;02-Dec-2026
"""

    records = parse_amfi_nav(sample_data)

    assert len(records) == 3

    assert records[0].scheme_code == 149366
    assert records[0].scheme_name == "HDFC Multi Cap Fund"
    assert records[0].plan == "Regular Plan"
    assert records[0].nav == 19.352
    assert records[0].nav_date == date(2026, 12, 1)

    assert records[1].scheme_code == 149368
    assert records[1].plan == "Direct Plan"
    assert records[1].nav == 20.475


def test_parse_amfi_nav_ignores_invalid_rows():
    """Verify that malformed records are skipped."""

    sample_data = """
HDFC Mutual Fund
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.475;01-Dec-2026
Invalid;Record;With;Wrong;Data
"""

    records = parse_amfi_nav(sample_data)

    assert len(records) == 1
    assert records[0].scheme_code == 149368


def test_parse_amfi_nav_sorts_records():
    """Verify chronological sorting within each scheme."""

    sample_data = """
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.436;07-Dec-2026
149368;HDFC Multi Cap Fund;Direct Plan;Growth Option;INF179KC1BS5;;20.475;01-Dec-2026
"""

    records = parse_amfi_nav(sample_data)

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