import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError
from pydantic import ValidationError

from models import AIResponse

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")


# Initialise Gemini client
client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"

def call_gemini_with_retry(prompt: str):
    """Retry once for temporary API errors."""
    for attempt in range(1, 3):
        try:
            return client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_json_schema": AIResponse.model_json_schema(),
                },
            )
        except APIError as error:
            retryable_codes = {429, 500, 502, 503, 504}

            if error.code not in retryable_codes or attempt == 2:
                raise

            print(f"Temporary API error ({error.code}). Retrying...")
            time.sleep(2)

def generate_and_validate(prompt: str) -> AIResponse:
    """Generate structured JSON using Gemini and validate it."""

     # Call Gemini with temporary API error handling
    response = call_gemini_with_retry(prompt)


    # Validate Gemini's JSON response
    result = AIResponse.model_validate_json(response.text)
    
    return result

def generate_with_retry(prompt: str) -> AIResponse:
    """Generate a response and retry once if validation fails."""

    # First attempt
    try:
        print("\nAttempt 1: Sending request to Gemini...")

        result = generate_and_validate(prompt)

        print("Attempt 1: Validation successful!")
        return result

    except ValidationError as error:
        print("\nAttempt 1: Validation failed!")
        print(error)

        # Prepare a correction prompt
        retry_prompt = f"""
        {prompt}

        IMPORTANT: Your previous response failed validation.

        Validation errors:
        {error}

        Please correct the response and return valid JSON
        that strictly follows the required schema.
        """

        # Second and final attempt
        print("\nAttempt 2: Retrying with validation feedback...")

        result = generate_and_validate(retry_prompt)

        print("Attempt 2: Validation successful!")
        return result



if __name__ == "__main__":

    prompt = """
    Explain the concept of an AI agent.

    Return a structured response containing:
    - title
    - summary
    - key_points
    - technical_terms
    - difficulty

    Follow the required JSON schema exactly.
    """

    try:
        final_result = generate_with_retry(prompt)

        print("\nFinal validated response:")
        print(final_result.model_dump_json(indent=2))

    except ValidationError as error:
        print("\nBoth attempts failed validation.")
        print(error)
