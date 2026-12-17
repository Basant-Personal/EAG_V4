# Assignment 02 – AI Agent Playground

## 1. Project Overview

AI Agent Playground is a Chrome extension integrated with a FastAPI backend that demonstrates structured AI response generation using two different LLM providers:

- **Gemini 3.5 Flash Lite** – Cloud-based LLM.
- **Ollama Gemma 3 4B** – Locally hosted LLM.

The application allows users to submit prompts, view responses as they stream in, and receive structured JSON output validated against a predefined Pydantic schema.

### Key Features

- Integration with Gemini and Ollama through a common backend.
- Real-time streaming of model responses.
- Structured JSON generation using a predefined schema.
- Pydantic validation of every completed response.
- One automatic retry when response validation fails, with validation errors included in the correction prompt.
- Chrome extension interface with provider selection.
- Automated tests for schema validation and retry behaviour.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | Chrome Extension (Manifest V3), HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Cloud LLM | Google Gemini 3.5 Flash Lite |
| Local LLM | Ollama – Gemma 3 4B |
| Structured validation | Pydantic |
| Streaming | Server-Sent Events (SSE) |
| Automated testing | Pytest |


## 3. Application Architecture

The application follows a frontend-backend architecture. The Chrome extension communicates with a FastAPI backend, which manages LLM provider selection, response streaming and structured validation.

### Request Flow

1. The user selects an AI provider (Gemini or Ollama) and enters a prompt in the Chrome extension.
2. The extension sends the prompt and selected provider to the FastAPI backend.
3. The backend invokes the corresponding LLM provider.
4. The model response is streamed progressively to the frontend using Server-Sent Events (SSE).
5. Once generation is complete, the backend validates the complete JSON response against the Pydantic `AIResponse` schema.
6. If validation fails, the backend sends a correction prompt containing the validation errors and retries once.
7. If validation succeeds, the structured response is returned to the frontend and displayed in the result panel.

### Architecture Diagram

```text
              USER
                |
                v
       CHROME EXTENSION
       (HTML / CSS / JS)
                |
                | HTTP POST
                | /generate/stream
                v
          FASTAPI BACKEND
                |
         Provider Selection
                |
          +-----+-----+
          |           |
          v           v
       GEMINI       OLLAMA
       (Cloud)      (Local)
          |           |
          +-----+-----+
                |
                v
        STREAM RESPONSE
             (SSE)
                |
                v
       COMPLETE JSON RESPONSE
                |
                v
       PYDANTIC VALIDATION
                |
          +-----+-----+
          |           |
        Valid       Invalid
          |           |
          v           v
       SUCCESS    RETRY ONCE
          |       WITH VALIDATION
          |          ERRORS
          |           |
          |      VALIDATE AGAIN
          |           |
          +-----+-----+
                |
                v
       STRUCTURED RESULT
       IN CHROME EXTENSION
```
## 4. Project Structure and File Descriptions

```text
Assignment-02/
│
├── README.md
├── benchmark-results.md
│
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── benchmark.py
│   ├── benchmark-results.csv
│   ├── requirements.txt
│   ├── .gitignore
│   │
│   ├── test_models.py
│   ├── test_endpoint_validation.py
│   ├── test_ollama_validation_retry.py
│   ├── test_retry_failure.py
│   ├── test_stream_retry.py
│   │
│   ├── test_gemini.py
│   ├── test_gemini_json.py
│   ├── test_gemini_retry.py
│   ├── test_gemini_stream.py
│   ├── test_api_retry.py
│
└── extension/
    ├── manifest.json
    ├── background.js
    ├── popup.html
    ├── popup.css
    └── popup.js
```

### Backend files

| File | Purpose |
|---|---|
| `main.py` | Main FastAPI application. Handles API requests, provider selection, streaming, JSON validation and retry logic. |
| `models.py` | Defines the Pydantic response schema (`AIResponse` and `TechnicalTerm`). |
| `benchmark.py` | Script used to execute the benchmark. |
| `benchmark-results.csv` | Raw measurements from all 18 runs. |
| `requirements.txt` | Lists Python packages required by the backend. |
| `.gitignore` | Excludes environment files, virtual environments and Python cache files. |


### Automated test files

| File | Purpose |
|---|---|
| `test_models.py` | Tests successful validation of sample data against the Pydantic schema. |
| `test_endpoint_validation.py` | Tests the FastAPI Gemini endpoint's retry after a simulated validation failure. |
| `test_ollama_validation_retry.py` | Tests the Ollama endpoint's retry after a simulated validation failure. |
| `test_retry_failure.py` | Tests that processing stops after two consecutive validation failures. |
| `test_stream_retry.py` | Tests streaming validation retry behaviour using simulated responses. |

### Manual test scripts

These scripts are intended to be executed individually when testing actual Gemini API behaviour. They are not part of the automated pytest suite.

| File | Purpose |
|---|---|
| `test_gemini.py` | Tests basic connectivity and text generation using Gemini. |
| `test_gemini_json.py` | Tests structured JSON generation using Gemini and Pydantic validation. |
| `test_gemini_retry.py` | Tests retry handling for temporary API errors and validation failures. |
| `test_gemini_stream.py` | Tests Gemini response streaming and validation retry. |
| `test_api_retry.py` | Simulates an API error to test retry handling. |

### Chrome extension files

| File | Purpose |
|---|---|
| `manifest.json` | Defines the Chrome Manifest V3 extension configuration and permissions. |
| `background.js` | Handles the extension toolbar action and opens the application in a browser tab. |
| `popup.html` | Defines the user interface, including provider selection, prompt input and result panels. |
| `popup.css` | Controls the visual styling, layout and scrolling behaviour. |
| `popup.js` | Handles user interactions, backend communication, SSE streaming and structured response display. |

Configuration: Create a local .env file containing the Gemini API key and set up a Python virtual environment (.venv/) before running the backend. Neither is included in the GitHub repository.

## 5. Setup and Execution

### Prerequisites

- Python 3.11 or later
- Google Gemini API key (Google AI Studio)
- Ollama installed locally
- Chrome browser
- Git

### A. Backend Setup

1. Navigate to the backend directory:

```bash
cd Assignments/Assignment-02/backend
```

2. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file and add the Gemini API key:

```text
GEMINI_API_KEY=your_api_key_here
```

### B. Ollama Setup

1. Install Ollama from https://ollama.com.
2. Download the model:

```bash
ollama pull gemma3:4b
```

3. Ensure Ollama is running locally.

The backend connects to the Ollama API at:

```text
http://localhost:11434
```

### C. Start the FastAPI Backend

From the backend directory, with the virtual environment activated:

```bash
uvicorn main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

FastAPI interactive API documentation:

http://127.0.0.1:8000/docs

### D. Load the Chrome Extension

1. Open Chrome and navigate to `chrome://extensions`.
2. Enable **Developer mode**.
3. Select **Load unpacked**.
4. Browse to the Assignment-02 `extension` directory.
5. Select the extension folder.
6. Click the AI Agent Playground extension icon.

The application opens in a browser tab.

### E. Run Automated Tests

From the backend directory, with the virtual environment activated:

```bash
python -m pytest -v
```

The automated tests cover schema validation, endpoint validation retries and streaming retry behaviour. The backend needs both services available when using the respective provider—Gemini needs a valid API key, while Ollama needs its local service and model running.


## 6. Benchmark Summary

Gemini 3.5 Flash Lite and Ollama Gemma 3 4B were evaluated using three representative tasks, with three runs per task.

| Metric | Gemini | Ollama |
|---|---:|---:|
| Success rate | 66.7% | 100% |
| Valid JSON rate | 66.7% | 100% |
| Average latency | 3.16 sec | 20.72 sec |

Gemini offered lower latency but experienced temporary HTTP 503 errors. Ollama completed all requests successfully, with higher response latency.

For the detailed methodology, observations, cost comparison and run-level data, see [Benchmark Results](benchmark-results.md).
Raw measurements are available in backend/benchmark-results.csv.