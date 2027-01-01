import sys
from pathlib import Path

import httpx
from fastmcp import FastMCP

# Add the Assignment-04 project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from datetime import date

from mcp_server.tools.amfi_nav import (
    fetch_amfi_nav_history,
    parse_amfi_historical_nav,
)
from mcp_server.tools.amfi_nav import search_amfi_scheme as find_amfi_scheme
from mcp_server.tools.calculate_metrics import (
    calculate_fund_performance_for_period,
)
from mcp_server.tools.internet import (
    fetch_webpage,
    web_search,
)

mcp = FastMCP("MF Research MCP Server")


@mcp.tool
def health_check() -> str:
    """Check whether the Mutual Fund Research MCP server is running."""
    return "MF Research MCP Server is operational."


@mcp.tool
def search_internet(query: str, max_results: int = 5) -> dict:
    """Search the internet for relevant research information using Tavily."""
    return web_search(query, max_results)


@mcp.tool
def retrieve_webpage(url: str) -> dict:
    """Retrieve and extract readable content from a public webpage."""
    return fetch_webpage(url)

@mcp.tool
def search_amfi_scheme(
    fund_name: str,
    plan: str,
    option: str,
) -> list[dict]:
    """Search AMFI for a mutual fund scheme using its name, plan and option."""
    try:
        return find_amfi_scheme(fund_name, plan, option)
    except (ValueError, RuntimeError) as exc:
        return [{"error": str(exc)}]

@mcp.tool
def analyse_fund_performance(
    scheme_code: int,
    category: str,
    start_date: str,
    end_date: str,
) -> dict:
    """
    Analyse mutual fund performance using historical AMFI NAV data.

    Dates must be supplied in YYYY-MM-DD format.
    """
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)

        if start >= end:
            return {"error": "End date must be after start date."}

        if end > date.today():
            return {"error": "End date cannot be in the future."}

        raw_data = fetch_amfi_nav_history(start, end)
        records = parse_amfi_historical_nav(raw_data)

        return calculate_fund_performance_for_period(
            records=records,
            scheme_code=scheme_code,
            category=category,
            start_date=start,
            end_date=end,
        )

    except ValueError as exc:
        return {"error": str(exc)}

    except httpx.HTTPError as exc:
        return {"error": f"AMFI network request failed: {exc!s}"}

    except RuntimeError as exc:
        return {"error": str(exc)}

if __name__ == "__main__":
    mcp.run()