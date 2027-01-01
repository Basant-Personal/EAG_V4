
import asyncio
from pathlib import Path

import pytest
from fastmcp import Client

SERVER_PATH = (
    Path(__file__).resolve().parent.parent
    / "mcp_server"
    / "server.py"
)


async def call_mcp_tool(tool_name, arguments=None):
    """Connect to MCP server and execute a tool."""

    async with Client(SERVER_PATH) as client:
        return await client.call_tool(tool_name, arguments or {})


async def discover_mcp_tools():
    """Connect to MCP server and discover available tools."""

    async with Client(SERVER_PATH) as client:
        return await client.list_tools()


# --------------------------------------------------
# Test 1: MCP tool discovery
# --------------------------------------------------

def test_mcp_tool_discovery():

    tools = asyncio.run(discover_mcp_tools())

    tool_names = {tool.name for tool in tools}

    print("\nAvailable MCP tools:")
    for name in sorted(tool_names):
        print(f"- {name}")

    expected_tools = {
        "health_check",
        "search_internet",
        "retrieve_webpage",
        "search_amfi_scheme",
        "analyse_fund_performance",
    }

    assert expected_tools.issubset(tool_names)


# --------------------------------------------------
# Test 2: MCP health check
# --------------------------------------------------

def test_mcp_health_check():

    result = asyncio.run(
        call_mcp_tool("health_check")
    )

    assert result.data == "MF Research MCP Server is operational."


# --------------------------------------------------
# Test 3: Empty search query
# --------------------------------------------------

def test_mcp_empty_search_query():

    result = asyncio.run(
        call_mcp_tool(
            "search_internet",
            {"query": ""},
        )
    )

    assert result.data["error"] == "Search query cannot be empty."


# --------------------------------------------------
# Test 4: Invalid URL
# --------------------------------------------------

def test_mcp_invalid_url():

    result = asyncio.run(
        call_mcp_tool(
            "retrieve_webpage",
            {"url": "ftp://example.com"},
        )
    )

    assert "error" in result.data


# --------------------------------------------------
# Test 5: Actual internet search
# --------------------------------------------------

@pytest.mark.integration
def test_mcp_internet_search():

    result = asyncio.run(
        call_mcp_tool(
            "search_internet",
            {
                "query": "HDFC Flexicap Fund Direct Growth official factsheet",
                "max_results": 3,
            },
        )
    )

    assert "error" not in result.data
    assert "results" in result.data
    assert len(result.data["results"]) > 0


# --------------------------------------------------
# Test 6: AMFI scheme search
# --------------------------------------------------

@pytest.mark.integration
def test_mcp_amfi_scheme_search():

    result = asyncio.run(
        call_mcp_tool(
            "search_amfi_scheme",
            {
                "fund_name": "HDFC Flexi Cap",
                "plan": "Direct",
                "option": "Growth",
            },
        )
    )

    assert isinstance(result.data, list)
    assert len(result.data) > 0
    assert "error" not in result.data[0]

    scheme = result.data[0]

    assert scheme["scheme_code"] > 0
    assert "HDFC" in scheme["scheme_name"]
    assert "Direct" in scheme["plan"]
    assert "Growth" in scheme["option"]


# --------------------------------------------------
# Test 7: Historical fund performance
# --------------------------------------------------

@pytest.mark.integration
def test_mcp_fund_performance():

    # First discover the scheme.
    scheme_result = asyncio.run(
        call_mcp_tool(
            "search_amfi_scheme",
            {
                "fund_name": "HDFC Flexi Cap",
                "plan": "Direct",
                "option": "Growth",
            },
        )
    )

    assert isinstance(scheme_result.data, list)
    assert len(scheme_result.data) > 0
    assert "error" not in scheme_result.data[0]

    scheme = scheme_result.data[0]

    # Then analyse its historical performance.
    result = asyncio.run(
        call_mcp_tool(
            "analyse_fund_performance",
            {
                "scheme_code": scheme["scheme_code"],
                "category": "Direct Growth",
                "start_date": "2026-10-02",
                "end_date": "2026-12-30",
            },
        )
    )

    assert "error" not in result.data
    assert result.data["scheme_code"] == scheme["scheme_code"]
    assert "absolute_return_percentage" in result.data
    assert "cagr_percentage" in result.data
