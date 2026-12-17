import json
import os

from dotenv import load_dotenv
from google import genai
from models import AIResponse
from pydantic import ValidationError


def main():

    # Load API key
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env")

    # Initialise Gemini client
    client = genai.Client(api_key=api_key)

    # Ask Gemini to generate structured JSON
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

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": AIResponse.model_json_schema(),
        }
    )

    print("\nGemini raw JSON response:\n")
    print(response.text)

    try:
        result = AIResponse.model_validate_json(response.text)

        print("\nPydantic validation successful!")
        print(result)

    except ValidationError as error:
        print("\nPydantic validation failed!")
        print(error)

    except (json.JSONDecodeError, TypeError) as error:
        print("\nCould not parse Gemini response as JSON!")
        print(error)


if __name__ == "__main__":
    main()
