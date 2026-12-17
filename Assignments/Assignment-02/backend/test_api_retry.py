from unittest.mock import patch

import test_gemini_retry
from google.genai.errors import APIError


def main():
    with patch.object(
        test_gemini_retry.client.models,
        "generate_content",
        side_effect=APIError(400, {"message": "Invalid request"}),
    ) as mock_call:

        try:
            test_gemini_retry.call_gemini_with_retry("Test prompt")
        except APIError as error:
            print("\nAPI error:", error.code)
            print("Message:", error.message)

        print("Number of API calls:", mock_call.call_count)

if __name__ == "__main__":
    main()