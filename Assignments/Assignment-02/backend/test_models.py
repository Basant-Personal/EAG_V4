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
def test_valid_sample_data():
    result = AIResponse.model_validate(sample_data)

    assert result.title == "Introduction to AI Agents"
    assert result.difficulty == "intermediate"
    assert len(result.key_points) == 3
    assert len(result.technical_terms) == 1