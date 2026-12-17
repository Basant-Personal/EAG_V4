import json
import os
import time
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from google import genai
from google.genai.errors import APIError
from models import AIResponse
from pydantic import BaseModel, ValidationError

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"


def generate_gemini_stream(prompt: str):
    """Open a Gemini streaming request."""

    return client.models.generate_content_stream(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": AIResponse.model_json_schema(),
        },
    )


def generate_ollama_stream(prompt: str):
    """Open an Ollama streaming request."""

    with httpx.stream(
        "POST",
        "http://localhost:11434/api/generate",
        json={
            "model": "gemma3:4b",
            "prompt": prompt,
            "format": AIResponse.model_json_schema(),
            "stream": True,
        },
        timeout=300.0,
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines():
            if not line:
                continue

            data = json.loads(line)

            if data.get("error"):
                raise RuntimeError(data["error"])

            if data.get("response"):
                yield data["response"]



def format_sse(event: str, data: dict) -> str:
    """Format data as a Server-Sent Event."""
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"

class GenerateRequest(BaseModel):
    prompt: str
    provider: Literal["gemini", "ollama"] = "gemini"

app = FastAPI(
    title="AI Agent API",
    description="Backend for Assignment 02",
    version="1.0.0",
)


@app.get("/")
def home():
    return {"message": "AI Agent API is running"}


@app.post("/generate", response_model=AIResponse)
def generate(request: GenerateRequest):

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=request.prompt,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": AIResponse.model_json_schema(),
        },
    )

    result = AIResponse.model_validate_json(response.text)
    
    return result





@app.post("/generate/stream")
def generate_stream(request: GenerateRequest):

    def stream_response():
        prompt = request.prompt
        schema_attempt = 1

        while schema_attempt <= 2:
            api_attempt = 1
            complete_response = ""

            while api_attempt <= 2:
                complete_response = ""

                try:
                    yield format_sse(
                        "status",
                        {
                            "schema_attempt": schema_attempt,
                            "api_attempt": api_attempt,
                            "message": "Starting generation"
                        }
                    )

                    if request.provider == "gemini":
                        response_stream = generate_gemini_stream(prompt)
                    else:
                        response_stream = generate_ollama_stream(prompt)

                    for chunk in response_stream:
                        text = chunk.text if request.provider == "gemini" else chunk

                        if text:
                            complete_response += text

                            yield format_sse(
                                "chunk",
                                {
                                    "schema_attempt": schema_attempt,
                                    "api_attempt": api_attempt,
                                    "text": text
                                }
                            )

                    # Validate the complete JSON response
                    result = AIResponse.model_validate_json(
                        complete_response
                    )

                    yield format_sse(
                        "complete",
                        result.model_dump()
                    )
                    return

                except APIError as error:
                    retryable_codes = {429, 500, 502, 503, 504}

                    if error.code in retryable_codes and api_attempt == 1:
                        yield format_sse(
                            "retry",
                            {
                                "schema_attempt": schema_attempt,
                                "api_attempt": api_attempt,
                                "discard_partial": True,
                                "message": (
                                    f"Temporary API error ({error.code}). "
                                    "Retrying the stream."
                                )
                            }
                        )

                        api_attempt += 1
                        time.sleep(2)
                        continue

                    yield format_sse(
                        "error",
                        {
                            "code": error.code,
                            "message": error.message
                        }
                    )
                    return

                except ValidationError as error:
                    yield format_sse(
                        "validation_failed",
                        {
                            "schema_attempt": schema_attempt,
                            "errors": error.errors(),
                            "discard_partial": True
                        }
                    )

                    if schema_attempt == 2:
                        yield format_sse(
                            "error",
                            {
                                "message": (
                                    "Both schema validation attempts failed."
                                )
                            }
                        )
                        return

                    schema_attempt += 1

                    prompt = f"""
                    {request.prompt}

                    Your previous response failed validation.

                    Validation errors:
                    {error}

                    Correct the response and return JSON strictly
                    following the required schema.
                    """

                    break

    return StreamingResponse(
        stream_response(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )

