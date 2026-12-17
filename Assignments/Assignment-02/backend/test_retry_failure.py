from unittest.mock import patch

from pydantic import ValidationError


def generate_and_validate():
    """Simulate a failed validation."""
    raise ValidationError.from_exception_data(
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
    )


def generate_with_retry():
    """Attempt validation twice, then stop."""

    for attempt in range(1, 3):
        try:
            print(f"\nAttempt {attempt}: Validating response...")
            result = generate_and_validate()

            print("Validation successful!")
            return result

        except ValidationError as error:
            print(f"Attempt {attempt}: Validation failed!")
            print(error)

    print("\nBoth attempts failed. Stopping without a third attempt.")


def test_stops_after_two_validation_failures():

    with patch(
        __name__ + ".generate_and_validate",
        side_effect=ValidationError.from_exception_data(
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
    ) as mock_generate:

        result = generate_with_retry()

        assert result is None
        assert mock_generate.call_count == 2
