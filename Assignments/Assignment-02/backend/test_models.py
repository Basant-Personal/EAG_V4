
from models import AIResponse

sample_data = {
    "title": "Introduction to AI Agents",
    "summary": "AI agents perceive, reason and act to achieve goals.",
    "key_points": [
        "Agents perceive their environment.",
        "Agents can use tools.",
        "Agents work towards defined goals."
    ],
    "technical_terms": [
        {
            "term": "AI Agent",
            "definition": "A system that uses reasoning and actions to achieve goals."
        }
    ],
    "difficulty": "intermediate"
}

# Validate the sample data
from pydantic import ValidationError

# Validate the sample data
try:
    result = AIResponse.model_validate(sample_data)
    print("Validation successful!")
    print(result)

except ValidationError as error:
    print("\nValidation failed!")
    print(error)