
import main
from fastapi.testclient import TestClient
from models import AIResponse


def test_ollama_retries_after_validation_failure(monkeypatch):

    client = TestClient(main.app)

    valid_result = AIResponse(
        title="AI Agents",
        summary="An AI agent perceives, reasons, and acts.",
        key_points=["Perception", "Reasoning", "Action"],
        technical_terms=[],
        difficulty="beginner",
    )

    simulated_streams = [
        ['{"title": "Incomplete response"'],
        [valid_result.model_dump_json()],
    ]

    call_count = 0

    def fake_ollama_stream(prompt):
        nonlocal call_count

        response = simulated_streams[call_count]
        call_count += 1

        return iter(response)

    monkeypatch.setattr(
        main,
        "generate_ollama_stream",
        fake_ollama_stream,
    )

    response = client.post(
        "/generate/stream",
        json={
            "prompt": "Explain AI agents",
            "provider": "ollama",
        },
    )

    assert response.status_code == 200
    assert "event: validation_failed" in response.text
    assert "event: complete" in response.text
    assert call_count == 2
