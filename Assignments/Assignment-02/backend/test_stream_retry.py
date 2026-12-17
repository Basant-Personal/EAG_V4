from unittest.mock import patch

import test_gemini_stream
from pydantic import ValidationError

# Simulate a validation failure on attempt 1
# and a successful response on attempt 2

valid_result = test_gemini_stream.AIResponse(
    title="AI Agents",
    summary="An AI agent perceives, reasons and acts.",
    key_points=["Perception", "Reasoning", "Action"],
    technical_terms=[
        {
            "term": "Perception",
            "definition": "Gathering information from the environment."
        }
    ],
    difficulty="beginner",
)

def test_validation_failure_then_success():

    with patch.object(
        test_gemini_stream,
        "stream_and_validate",
        side_effect=[
            ValidationError.from_exception_data(
                "AIResponse",
                [
                    {
                        "type": "literal_error",
                        "loc": ("difficulty",),
                        "input": "expert",
                        "ctx": {
                            "expected": "'beginner', 'intermediate' or 'advanced'"
                        },
                    }
                ],
            ),
            valid_result,
        ],
    ) as mock_stream:

        result = test_gemini_stream.generate_with_retry("Test prompt")

        assert result.title == "AI Agents"
        assert mock_stream.call_count == 2