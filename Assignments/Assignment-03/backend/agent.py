"""
Mutual Fund Research Agent

Purpose:
    Research Indian mutual fund schemes using credible
    financial sources and structured data.

Responsibilities:
    1. Provide tools for mutual fund research.
    2. Search for credible financial information.
    3. Retrieve and examine external research sources.
    4. Retrieve historical NAV data from AMFI.
    5. Perform deterministic mutual fund performance calculations.

Market:
    Indian mutual fund industry.

Primary sources:
    AMFI, SEBI and official Asset Management Company websites.
"""
from datetime import date, timedelta

import httpx
from google.genai import types
from llm import generate_response
from tools.amfi_nav import (
    fetch_amfi_nav_history,
    parse_amfi_historical_nav,
    search_amfi_scheme,
)
from tools.calculate_metrics import calculate_fund_performance_for_period
from tools.fetch_webpage import fetch_webpage
from tools.web_search import web_search


def get_recent_nav_date_range(days: int = 89) -> dict:
    """
    Calculate a recent NAV analysis period.

    The end date is the current system date.
    The start date is the specified number of days earlier.
    An 89-day difference gives an inclusive 90-calendar-day
    period, matching the AMFI historical NAV limit.
    """

    end_date = date.today()
    start_date = end_date - timedelta(days=days)

    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "period_days": days,
    }

# ---------------------------------------------------------
# TOOL IMPLEMENTATIONS
# ---------------------------------------------------------

"""
Retrieve AMFI historical NAV data and calculate fund performance.

Args:
    scheme_code: Exact AMFI scheme code.
    category: Direct Growth, Direct IDCW, Regular Growth or Regular IDCW.
    start_date: Beginning of the analysis period (YYYY-MM-DD).
    end_date: End of the analysis period (YYYY-MM-DD).

Returns:
    Dictionary containing NAV observations, absolute return,
    CAGR and reliability information, or an error message.
"""

def analyse_fund_performance(
    scheme_code: int,
    category: str,
    start_date: str,
    end_date: str
) -> dict:
    """
    Retrieve AMFI NAV history and calculate fund performance.

    Dates must use YYYY-MM-DD format.
    """

    try:
        # Convert input strings into Python date objects.
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)

        # Retrieve historical NAV data from AMFI.
        raw_data = fetch_amfi_nav_history(start, end)

        # Convert raw AMFI data into structured records.
        records = parse_amfi_historical_nav(raw_data)

        if not records:
            return {
                "error": "No valid AMFI NAV records were retrieved."
            }

        # Calculate performance for the requested scheme.
        return calculate_fund_performance_for_period(
            records=records,
            scheme_code=scheme_code,
            category=category,
            start_date=start,
            end_date=end
        )

    except ValueError as exc:
        return {
            "error": f"Invalid input: {exc}"
        }

    except httpx.HTTPError as exc:
        return {
            "error": f"Unable to retrieve AMFI NAV data: {exc}"
        }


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
            "Search the internet for Indian mutual fund information, "
            "AMC factsheets, expense ratios, fund objectives and "
            "credible financial research sources. "
            "IMPORTANT: Supply exactly one string parameter named "
            "'query'. Do not use 'queries' or a list of search queries. "
            "Use max_results as an optional integer."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "query": types.Schema(
                    type=types.Type.STRING,
                    description="The mutual fund research search query."
                ),
                "max_results": types.Schema(
                    type=types.Type.INTEGER,
                    description="Maximum number of search results."
                )
            },
            required=["query"]
        )
    ),

    types.FunctionDeclaration(
        name="fetch_webpage",
        description=(
            "Retrieve a public webpage and extract its readable text. "
            "Use this to examine an AMC factsheet or other research "
            "source identified through web search."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "url": types.Schema(
                    type=types.Type.STRING,
                    description="The public webpage URL."
                )
            },
            required=["url"]
        )
    ),

    types.FunctionDeclaration(
        name="search_amfi_scheme",
        description=(
            "Find the exact AMFI scheme code for an Indian mutual fund. "
            "Use this tool before calculating fund performance. "
            "Search using the fund name, plan (Direct or Regular), "
            "and option (Growth or IDCW). "
            "Never guess or invent a scheme code."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "fund_name": types.Schema(
                    type=types.Type.STRING,
                    description="Mutual fund scheme name, e.g. HDFC Liquid Fund."
                ),
                "plan": types.Schema(
                    type=types.Type.STRING,
                    description="Investment plan: Direct or Regular."
                ),
                "option": types.Schema(
                    type=types.Type.STRING,
                    description="Scheme option: Growth or IDCW."
                ),
            },
            required=["fund_name", "plan", "option"]
        )
    ),

    types.FunctionDeclaration(
        name="analyse_fund_performance",
        description=(
            "Retrieve historical AMFI NAV data and calculate the "
            "absolute return and CAGR of an Indian mutual fund scheme "
            "for a specified period."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "scheme_code": types.Schema(
                    type=types.Type.INTEGER,
                    description="The exact AMFI scheme code."
                ),
                "category": types.Schema(
                    type=types.Type.STRING,
                    description=(
                        "One of: Direct Growth, Direct IDCW, "
                        "Regular Growth, Regular IDCW."
                    )
                ),
                "start_date": types.Schema(
                    type=types.Type.STRING,
                    description="Start date in YYYY-MM-DD format."
                ),
                "end_date": types.Schema(
                    type=types.Type.STRING,
                    description="End date in YYYY-MM-DD format."
                )
            },
            required=[
                "scheme_code",
                "category",
                "start_date",
                "end_date"
            ]
        )
    )
]


# Package declarations into a Gemini tool.
RESEARCH_TOOLS = [
    types.Tool(function_declarations=TOOL_DECLARATIONS)
]


# ---------------------------------------------------------
# TOOL EXECUTION DISPATCHER
# ---------------------------------------------------------

AVAILABLE_TOOLS = {
    "web_search": web_search,
    "fetch_webpage": fetch_webpage,
     "search_amfi_scheme": search_amfi_scheme,
    "analyse_fund_performance": analyse_fund_performance
}


def execute_tool(tool_name: str, arguments: dict) -> dict:
    """
    Execute a Python tool requested by Gemini.

    Returns a structured result or an informative error.
    """

    tool_function = AVAILABLE_TOOLS.get(tool_name)

    if tool_function is None:
        return {
            "error": f"Unknown tool requested: {tool_name}"
        }

    try:
        return tool_function(**arguments)

    except (TypeError, ValueError) as exc:
        return {
            "error": f"Invalid tool arguments: {exc}"
        }

    except RuntimeError as exc:
        return {
            "error": f"Tool execution failed: {exc}"
        }

# ---------------------------------------------------------
# AGENTIC EXECUTION LOOP
# ---------------------------------------------------------

MAX_ITERATIONS = 8


def run_agent(user_query: str) -> dict:
    """
    Run the mutual fund research agent.

    The agent repeatedly calls Gemini, executes requested
    Python tools, and returns tool results to Gemini until
    a final response is generated or the iteration limit
    is reached.

    Args:
        user_query: Research question submitted by the user.

    Returns:
        Dictionary containing the final answer and execution trace.
    """

    # Preserve the complete conversation history.
    conversation = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_query)]
        )
    ]

    # Record model calls and tool executions for the frontend.
    execution_trace = []


    # Guide Gemini on how to conduct mutual fund research.
    recent_nav_period = get_recent_nav_date_range()

    system_instruction = f"""
    You are an Indian mutual fund research assistant.

    Follow these rules when answering research questions:

    1.  Use web_search with exactly one string argument named
        'query'. Never use 'queries' or a list of queries.

    2.  Use web_search to identify credible sources.
        Prefer AMFI, SEBI and official AMC websites.

    3.  After web_search, use fetch_webpage to retrieve and
        examine at least one relevant official or credible
        source before presenting factual research findings.
        Do not claim that a source was verified unless you
        actually retrieved and examined it.

    4.  Do not invent or assume NAV values, expense ratios,
        scheme codes, returns or investment objectives.

    5.  If information cannot be verified from available
        sources, clearly state that it could not be verified.

    6.  If a tool result contains a nav_date_warning, explicitly
        disclose the warning in your response. Do not present
        the associated NAV as current or verified. You may
        continue historical performance analysis using the
        scheme code if the historical NAV data is available.

    7.  For mutual fund performance analysis, follow this
        sequence:

    a.  First call search_amfi_scheme to identify the
        correct mutual fund scheme.

    b.  Specify the fund name, plan (Direct or Regular)
        and option (Growth or IDCW) accurately.

    c.  Use the exact scheme_code and comparison_category
        returned by search_amfi_scheme. Never guess or
        independently invent a scheme code.

    d.  If multiple matching schemes are returned, select
        only when the intended scheme is unambiguous.
        Otherwise, ask the user to clarify.

    e.  If no matching scheme is found, explain this
        clearly. Do not proceed with performance analysis.

    f.  Once the scheme is identified, call
        analyse_fund_performance with the exact scheme code,
        comparison category and requested date range.

    g.  For requests such as "last 3 months" or "last 90 days",
        use this exact date range calculated by Python:

        Start date: {recent_nav_period["start_date"]}
        End date: {recent_nav_period["end_date"]}

        Do not independently calculate or change these dates.
        Use them exactly when calling analyse_fund_performance.
        If the user explicitly specifies different dates, use
        the dates requested by the user, subject to AMFI's
        90-calendar-day limit.

    8.  Use analyse_fund_performance for calculations based
        on historical AMFI NAV data. Do not calculate
        financial returns by guessing or inventing NAV values.

    9.  For purely numerical NAV performance requests, use
        the AMFI scheme discovery and performance tools.
        Use web_search and fetch_webpage when additional
        research, such as scheme objectives, expense ratios
        or fund characteristics, is required.

    10.  Explain findings clearly and distinguish verified
        facts from estimates or limitations. Flag CAGR as
        potentially misleading for periods shorter than
        one year.

    11. Do not expose internal reasoning. Summarise relevant
        research decisions, tool calls and results instead.
    """


    # Configure Gemini to request tools without executing
    # them automatically. Our Python code controls execution.
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        tools=RESEARCH_TOOLS,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        )
    )


    # Continue until Gemini provides a final answer.
    for iteration in range(1, MAX_ITERATIONS + 1):

        # STEP 1: Send the complete conversation to Gemini.
        response = generate_response(
            contents=conversation,
            config=config
        )

        if not response.candidates:
            return {
                "answer": "Gemini returned no response candidates.",
                "execution_trace": execution_trace,
                "error": "Empty model response."
            }

        model_content = response.candidates[0].content
        if model_content is None:
            return {
                "answer": "Gemini returned a response candidate without content.",
                "execution_trace": execution_trace,
                "error": "Missing candidate content."
            }

        # STEP 2: Preserve the original model response,
        # including function calls and thought signatures.
        conversation.append(model_content)

        # Record this LLM interaction.
        execution_trace.append({
            "step": iteration,
            "type": "llm_response",
            "text": (
                response.text
                if not response.function_calls
                else None
            ),
            "function_calls": [
                {
                    "name": call.name,
                    "arguments": dict(call.args or {}),
                    "id": call.id
                }
                for call in (response.function_calls or [])
            ]
        })

        # STEP 3: Check whether Gemini requested any tools.
        function_calls = response.function_calls or []

        # No function calls means Gemini has produced
        # its final response.
        if not function_calls:

            # Start with Gemini's final response.
            final_answer = response.text or ""

            # Collect NAV warnings from actual tool results.
            nav_warnings = []

            for item in execution_trace:

                if item.get("type") != "tool_execution":
                    continue

                tool_result = item.get("result")

                # Scheme discovery returns a list of matching schemes.
                if isinstance(tool_result, list):
                    for scheme in tool_result:
                        if isinstance(scheme, dict):
                            warning = scheme.get("nav_date_warning")
                            if warning:
                                nav_warnings.append(
                                    f"{scheme.get('scheme_name', 'Fund')} "
                                    f"(NAV date: {scheme.get('nav_date')}): "
                                    f"{warning}"
                                )

            # Append warnings if Gemini has not already communicated them.
            for warning in nav_warnings:
                if warning not in final_answer:
                    final_answer += (
                        "\n\n**NAV Data Warning:** " + warning
                    )

            return {
                "answer": final_answer,
                "execution_trace": execution_trace,
                "iterations": iteration
            }

        # STEP 4: Execute each requested Python tool.
        function_response_parts = []

        for function_call in function_calls:

            tool_name = function_call.name
            if tool_name is None:
                return {
                    "answer": "Gemini returned a function call without a tool name.",
                    "execution_trace": execution_trace,
                    "error": "Missing function call name."
                }

            arguments = dict(function_call.args or {})

            tool_result = execute_tool(
                tool_name,
                arguments
            )

            # Record the tool execution and its result.
            execution_trace.append({
                "step": iteration,
                "type": "tool_execution",
                "tool": tool_name,
                "arguments": arguments,
                "result": tool_result
            })

            # Build the response Gemini expects.
            function_response_parts.append(
                types.Part.from_function_response(
                    name=tool_name,
                    response={"result": tool_result}
                )
            )

        # STEP 5: Add all tool results to conversation history.
        conversation.append(
            types.Content(
                role="user",
                parts=function_response_parts
            )
        )

    # STEP 6: Stop if the maximum number of iterations is reached.
    return {
        "answer": (
            "The agent reached its maximum iteration limit "
            "before producing a final answer."
        ),
        "execution_trace": execution_trace,
        "iterations": MAX_ITERATIONS,
        "error": "Maximum agent iterations reached."
    }
