import sys
from pathlib import Path

from fastmcp.exceptions import (
    ClientError,
    NotFoundError,
    ToolError,
    ValidationError,
)
from google.genai import types
from mcp.shared.exceptions import MCPError

# Resolve backend directory.
BACKEND_DIR = Path(__file__).resolve().parents[1]

# Import Gemini response generator.
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Import MCP client.
from agent.mcp_client import MCPClient
from llm import generate_response

MAX_ITERATIONS = 8
MCP_SERVER_PATH = BACKEND_DIR / "mcp_server" / "server.py"

def convert_mcp_tools_to_gemini(mcp_tools):
    """
    Convert MCP tool definitions into Gemini function declarations.

    MCP provides the tool name, description and JSON input schema.
    Gemini uses these declarations to decide which tools to invoke.
    """

    function_declarations = []

    for tool in mcp_tools:
        declaration = types.FunctionDeclaration(
            name=tool.name,
            description=tool.description or "",
            parameters_json_schema=tool.input_schema
        )

        function_declarations.append(declaration)

    return types.Tool(
        function_declarations=function_declarations
    )


async def run_agent(user_query: str) -> dict:
    """
    Run the research agent using an iterative
    Gemini and MCP tool-calling loop.
    """

    execution_trace = []

    async with MCPClient(MCP_SERVER_PATH) as mcp_client:

        # STEP 1: Discover MCP tools.
        mcp_tools = await mcp_client.list_tools()
        available_tool_names = {
            tool.name for tool in mcp_tools
        }

        print(f"Discovered {len(mcp_tools)} MCP tools.")

        # STEP 2: Convert MCP tools into Gemini declarations.
        gemini_tools = [convert_mcp_tools_to_gemini(mcp_tools)]

        # STEP 3: Configure Gemini.
        config = types.GenerateContentConfig(
            system_instruction=(
                "You are an Indian mutual fund research assistant. "
                "Answer user questions accurately. "
                "Use the available tools when external research "
                "or mutual fund data is required. "
                "Never invent scheme codes or NAV values. "
                "Use tool results as the source of factual information."
            ),
            tools=gemini_tools,  # type: ignore[arg-type]
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(disable=True)
            )
        )

        # STEP 4: Initialise conversation.
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=user_query)
                ]
            )
        ]

        # STEP 5: Iterative agent loop.
        for iteration in range(1, MAX_ITERATIONS + 1):

            print(f"\nAgent iteration: {iteration}")

            response = generate_response(
                contents=contents,
                config=config
            )

            if response is None:
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            function_calls = response.function_calls or []

            # No function calls means Gemini has
            # generated its final response.
            if not function_calls:

                answer = response.text or (
                    "Gemini did not return a text response."
                )

                execution_trace.append({
                    "step": iteration,
                    "type": "llm_response",
                    "text": answer
                })

                return {
                    "answer": answer,
                    "execution_trace": execution_trace,
                    "iterations": iteration
                }

            # Validate candidate content before
            # adding it to the conversation.
            if not response.candidates:
                raise RuntimeError(
                    "Gemini returned function calls without candidates."
                )

            model_content = response.candidates[0].content

            if model_content is None:
                raise RuntimeError(
                    "Gemini returned no candidate content."
                )

            # Preserve Gemini's function-call response.
            contents.append(model_content)

            # STEP 6: Execute requested MCP tools.
            function_response_parts = []

            for function_call in function_calls:

                tool_name = function_call.name

                # Handle missing tool name.
                if not tool_name:
                    print("Gemini returned a function call without a tool name.")

                    execution_trace.append({
                        "step": iteration,
                        "type": "tool_error",
                        "message": "Function call did not contain a tool name."
                    })

                    continue

                # Validate tool against discovered MCP tools.
                if tool_name not in available_tool_names:
                    print(f"Unknown MCP tool requested: {tool_name}")

                    tool_output = {
                        "error": True,
                        "message": f"Tool '{tool_name}' is not available."
                    }

                    execution_trace.append({
                        "step": iteration,
                        "type": "tool_error",
                        "tool_name": tool_name,
                        "message": tool_output["message"]
                    })

                    function_response_parts.append(
                        types.Part.from_function_response(
                            name=tool_name,
                            response=tool_output
                        )
                    )

                    continue

                # Extract arguments.
                tool_arguments = dict(function_call.args or {})

                print(f"\nExecuting MCP tool: {tool_name}")
                print(f"Arguments: {tool_arguments}")

                # Execute MCP tool with specific error handling.
                try:
                    tool_result = await mcp_client.call_tool(
                        tool_name,
                        tool_arguments
                    )

                    if tool_result.is_error:
                        tool_output = {
                            "error": True,
                            "message": str(tool_result.content)
                        }
                    else:
                        tool_output = tool_result.structured_content

                        if tool_output is None:
                            tool_output = {
                                "result": str(tool_result.content)
                            }

                except (ToolError, ValidationError, NotFoundError, ClientError, MCPError) as exc:

                    print(f"MCP tool error [{tool_name}]: {exc}")

                    tool_output = {
                        "error": True,
                        "message": str(exc)
                    }

                execution_trace.append({
                    "step": iteration,
                    "type": "tool_call",
                    "tool_name": tool_name,
                    "arguments": tool_arguments,
                    "result": tool_output
                })

                print(f"Tool execution completed: {tool_name}")

                # Prepare the tool response for Gemini.
                function_response_parts.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response=tool_output
                    )
                )

            # STEP 7: Add MCP results to conversation.
            if not function_response_parts:
                raise RuntimeError(
                    "Gemini requested tools, but no valid tool "
                    "calls could be executed."
                )

            contents.append(
                types.Content(
                    role="user",
                    parts=function_response_parts
                )
            )

        # Maximum iteration limit reached.
        return {
            "answer": (
                f"Research stopped after reaching the "
                f"maximum of {MAX_ITERATIONS} iterations."
            ),
            "execution_trace": execution_trace,
            "iterations": MAX_ITERATIONS
        }
