
"""
Mutual Fund Research Agent

Purpose:
    Research Indian mutual fund schemes using credible
    financial sources and structured data.

Responsibilities:
    1. Understand the user's mutual fund research request.
    2. Select appropriate research and analysis tools.
    3. Retrieve scheme information and financial data.
    4. Perform deterministic financial calculations.
    5. Compare mutual fund schemes.
    6. Generate an evidence-backed research report.

Market:
    Indian mutual fund industry.

Primary sources:
    AMFI, SEBI and official Asset Management Company websites.
"""

from google.genai import types

# ---------------------------------------------------------
# TOOL DECLARATIONS
# ---------------------------------------------------------

# These declarations describe our Python tools to Gemini.
# Gemini uses the descriptions and parameter schemas to
# decide which tool to call and what arguments to provide.

TOOL_DECLARATIONS = [
    types.FunctionDeclaration(
        name="web_search",
        description=(
            "Search the internet for technical information, "
            "engineering concepts, documentation and research sources."
        ),
        parameters={
            "type": "OBJECT",
            "properties": {
                "query": {
                    "type": "STRING",
                    "description": "The search query."
                },
                "max_results": {
                    "type": "INTEGER",
                    "description": "Maximum number of search results."
                }
            },
            "required": ["query"]
        }
    ),

    types.FunctionDeclaration(
        name="fetch_webpage",
        description=(
            "Fetch a public webpage and extract its readable text. "
            "Use this to examine the actual content of a search result."
        ),
        parameters={
            "type": "OBJECT",
            "properties": {
                "url": {
                    "type": "STRING",
                    "description": "The URL of the webpage to fetch."
                }
            },
            "required": ["url"]
        }
    ),

    types.FunctionDeclaration(
        name="calculate_metrics",
        description=(
            "Calculate the absolute and percentage reduction "
            "between two engineering measurements, such as "
            "API latency or response time."
        ),
        parameters={
            "type": "OBJECT",
            "properties": {
                "metric": {
                    "type": "STRING",
                    "description": "Name of the engineering metric."
                },
                "baseline": {
                    "type": "NUMBER",
                    "description": "Original measurement."
                },
                "improved": {
                    "type": "NUMBER",
                    "description": "New measurement."
                }
            },
            "required": ["metric", "baseline", "improved"]
        }
    )
]


# Package the declarations into a Gemini tool.
RESEARCH_TOOLS = [
    types.Tool(function_declarations=TOOL_DECLARATIONS)
]


# ---------------------------------------------------------
# TOOL IMPLEMENTATIONS
# ---------------------------------------------------------

# Import the actual Python functions.
# These are executed when Gemini requests a tool call.

from tools.calculate_metrics import calculate_metrics
from tools.fetch_webpage import fetch_webpage
from tools.web_search import web_search

# ---------------------------------------------------------
# TOOL EXECUTION DISPATCHER
# ---------------------------------------------------------

# Map Gemini's function names to Python implementations.
# This avoids writing separate if/else blocks throughout
# the agent loop.

AVAILABLE_TOOLS = {
    "web_search": web_search,
    "fetch_webpage": fetch_webpage,
    "calculate_metrics": calculate_metrics
}


def execute_tool(tool_name: str, arguments: dict) -> dict:
    """
    Execute the Python function requested by Gemini.

    Args:
        tool_name: Name of the requested function.
        arguments: Arguments supplied by Gemini.

    Returns:
        Structured result from the selected tool.
    """

    # STEP 1: Check whether the requested tool exists.
    tool_function = AVAILABLE_TOOLS.get(tool_name)

    if tool_function is None:
        return {
            "error": f"Unknown tool requested: {tool_name}"
        }

    # STEP 2: Execute the selected Python function.
    try:
        return tool_function(**arguments)

    except (TypeError, ValueError) as exc:
        return {
            "error": f"Invalid tool arguments: {exc!s}"
        }
