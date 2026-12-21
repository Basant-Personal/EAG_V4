
"""
Tool 1: Web Search using Tavily

Purpose:
    Allows the Engineering Research Agent to search the internet
    and retrieve relevant information for a research question.

How it works:
    1. Reads the Tavily API key from the environment.
    2. Validates the incoming search query.
    3. Calls the Tavily Search API.
    4. Extracts relevant fields from the API response.
    5. Returns results in a structured dictionary.

Design note:
    The tool returns structured data rather than formatted text.
    This makes it easier for the LLM to interpret the results
    and use them in subsequent steps.
"""

import os

from dotenv import load_dotenv
from tavily import (
    BadRequestError,
    InvalidAPIKeyError,
    KeylessUnsupportedEndpointError,
    MissingAPIKeyError,
    TavilyClient,
    TavilyKeylessLimitError,
    UsageLimitExceededError,
)

# ---------------------------------------------------------
# INITIALIZATION
# ---------------------------------------------------------

# Load environment variables from the .env file.
# This keeps API keys outside the source code.
load_dotenv()


# ---------------------------------------------------------
# TOOL FUNCTION
# ---------------------------------------------------------

def web_search(query: str, max_results: int = 5) -> dict:
    """
    Search the web using the Tavily API.

    Args:
        query (str): The topic or question to search for.
        max_results (int): Maximum number of search results.

    Returns:
        dict: Search answer and a list of structured search results.

    Note:
        This function is designed to be called by the AI agent.
        The agent will decide when to invoke it based on the
        user's research question.
    """

    # STEP 1: Retrieve API key securely from environment.
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        return {"error": "Tavily API key is not configured."}

    # STEP 2: Validate input before making an API call.
    if not query or not query.strip():
        return {"error": "Search query cannot be empty."}

    # Avoid unnecessarily large requests.
    max_results = max(1, min(max_results, 10))

    try:
        # STEP 3: Initialize Tavily client.
        client = TavilyClient(api_key=api_key)

        # STEP 4: Execute web search.
        # Exclude social and professional networking sources
        # that are not suitable as primary technical references.
        EXCLUDED_DOMAINS = [
            "linkedin.com"
        ]
        
        response = client.search(
            query=query,
            search_depth="basic",
            max_results=max_results,
            include_answer=True,
            exclude_domains=EXCLUDED_DOMAINS
        )

        # STEP 5: Extract only the fields needed by our agent.
        # This keeps the tool response compact and predictable.
        results = []

        for item in response.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "score": item.get("score", 0)
            })

        # STEP 6: Return structured output to the agent.
        return {
            "query": query,
            "answer": response.get("answer", ""),
            "results": results
        }

    except (
        BadRequestError,
        InvalidAPIKeyError,
        KeylessUnsupportedEndpointError,
        MissingAPIKeyError,
        TavilyKeylessLimitError,
        UsageLimitExceededError
    ) as exc:

        # Handle known Tavily API errors explicitly.
        error_message = str(exc)

        return {
            "error": f"Tavily search failed: {error_message}"
        }
