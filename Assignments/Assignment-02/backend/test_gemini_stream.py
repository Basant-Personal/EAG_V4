import os

from dotenv import load_dotenv
from google import genai

from models import AIResponse

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"

prompt = """
Explain how an AI agent works.

Return a structured response containing:
- title
- summary
- key_points
- technical_terms
- difficulty

Follow the required JSON schema exactly.
"""

from pydantic import ValidationError


def stream_and_validate(prompt: str) -> AIResponse:
    """Stream Gemini's response and validate the completed JSON."""

    response_stream = client.models.generate_content_stream(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": AIResponse.model_json_schema(),
        },
    )

    complete_response = ""

    for chunk in response_stream:
        if chunk.text:
            print(chunk.text, end="", flush=True)
            complete_response += chunk.text

    return AIResponse.model_validate_json(complete_response)


def generate_with_retry(prompt: str) -> AIResponse:
    """Retry once if the streamed JSON fails validation."""

    for attempt in range(1, 3):
        try:
            print(f"\n\nAttempt {attempt}: Streaming response...\n")

            result = stream_and_validate(prompt)

            print(f"\n\nAttempt {attempt}: Validation successful!")
            return result

        except ValidationError as error:
            print(f"\n\nAttempt {attempt}: Validation failed!")
            print(error)

            if attempt == 2:
                print("\nBoth attempts failed.")
                raise

            prompt = f"""
            {prompt}

            Your previous response failed validation.

            Validation errors:
            {error}

            Correct the response and return JSON strictly
            following the required schema.
            """


if __name__ == "__main__":
    prompt = """
    Explain how an AI agent works.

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

        print("\n\nFinal validated response:")
        print(final_result.model_dump_json(indent=2))

    except ValidationError:
        print("\nUnable to obtain a valid response after two attempts.")