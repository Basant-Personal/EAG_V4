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


if __name__ == "__main__":
    generate_with_retry()
