from fastapi.testclient import TestClient

import main
from models import AIResponse

client = TestClient(main.app)

# A valid response matching our Pydantic schema
valid_result = AIResponse(
    title="AI Agents",
    summary="An AI agent perceives, reasons, and acts.",
    key_points=["Perceive", "Reason", "Act"],
    technical_terms=[],
    difficulty="beginner",
)

# Simulate two streams:
# First response is invalid JSON.
# Second response is valid JSON.
simulated_streams = [
    ['{"title": "Incomplete response"'],
    [valid_result.model_dump_json()],
]

call_count = 0


def fake_gemini_stream(prompt):
    global call_count

    response = simulated_streams[call_count]
    call_count += 1

    class FakeChunk:
        def __init__(self, text):
            self.text = text

    return [FakeChunk(text) for text in response]


# Replace the actual Gemini stream function with our simulation
main.generate_gemini_stream = fake_gemini_stream

response = client.post(
    "/generate/stream",
    json={"prompt": "Explain AI agents"},
)

print("HTTP status:", response.status_code)
print("\nSSE response:\n")
print(response.text)
print("\nNumber of simulated streams:", call_count)
