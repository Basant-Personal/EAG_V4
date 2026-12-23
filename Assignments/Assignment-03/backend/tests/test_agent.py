from datetime import date, timedelta

from agent import get_recent_nav_date_range


def test_get_recent_nav_date_range():
    """
    Verify that the recent NAV period:
    - Ends on the current system date.
    - Starts 89 days before the end date.
    - Covers 90 calendar dates inclusively.
    """

    result = get_recent_nav_date_range()

    expected_end_date = date.today()
    expected_start_date = expected_end_date - timedelta(days=89)

    assert result["end_date"] == expected_end_date.isoformat()
    assert result["start_date"] == expected_start_date.isoformat()
    assert result["period_days"] == 89