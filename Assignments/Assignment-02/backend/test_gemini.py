import os

from dotenv import load_dotenv
from google import genai


def main():

    # Load API key from .env
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env")

    # Initialise Gemini client
    client = genai.Client(api_key=api_key)

    # Send a simple test prompt
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Explain an AI agent in three simple sentences."
    )

    print("\nGemini response:\n")
    print(response.text)

if __name__ == "__main__":
    main()