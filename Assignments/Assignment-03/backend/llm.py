
"""
LLM Integration Module

Purpose:
    Initialise the Gemini client and provide a reusable
    interface for generating model responses.

Design:
    Keep all Gemini-specific configuration and API calls
    in this module. The agent.py module will use these
    functions without needing to manage the API client.
"""

import os

from dotenv import load_dotenv
from google import genai

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

# Load API credentials from the backend/.env file.
load_dotenv()

# Use the same model as Assignment-02 for consistency.
MODEL_NAME = "gemini-3.5-flash-lite"

# Retrieve the Gemini API key.
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check the backend/.env file."
    )


# ---------------------------------------------------------
# GEMINI CLIENT
# ---------------------------------------------------------

# Initialise one reusable client instead of creating
# a new client for every model request.
client = genai.Client(api_key=API_KEY)


# ---------------------------------------------------------
# GENERATE MODEL RESPONSE
# ---------------------------------------------------------

def generate_response(contents, config=None):
    """
    Send a request to Gemini and return its response.

    Args:
        contents: Prompt or conversation history.
        config: Optional Gemini generation configuration.

    Returns:
        Gemini GenerateContentResponse object.

    Note:
        Tool declarations and generation settings will be
        supplied by the agent when it calls this function.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=config
    )

    return response
