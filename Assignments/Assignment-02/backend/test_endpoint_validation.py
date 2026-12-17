import main
from fastapi.testclient import TestClient
from models import AIResponse


def test_endpoint_retries_after_validation_failure(monkeypatch):

    client = TestClient(main.app)

    valid_result = AIResponse(
        title="AI Agents",
        summary="An AI agent perceives, reasons, and acts.",
        key_points=["Perceive", "Reason", "Act"],
        technical_terms=[],
        difficulty="beginner",
    )

    simulated_streams = [
        ['{"title": "Incomplete response"'],
        [valid_result.model_dump_json()],
    ]

    call_count = 0

    def fake_gemini_stream(prompt):
        nonlocal call_count

        response = simulated_streams[call_count]
        call_count += 1

        class FakeChunk:
            def __init__(self, text):
                self.text = text

        return [FakeChunk(text) for text in response]

    monkeypatch.setattr(
        main,
        "generate_gemini_stream",
        fake_gemini_stream,
    )

    response = client.post(
        "/generate/stream",
        json={"prompt": "Explain AI agents", "provider": "gemini"},
    )

    assert response.status_code == 200
    assert "event: validation_failed" in response.text
    assert "event: complete" in response.text
    assert call_count == 2
