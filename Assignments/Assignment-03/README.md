# Mutual Fund Research Agent

An agentic AI research assistant for Indian mutual funds. The application uses Google Gemini to plan research, select and invoke tools, incorporate tool results into the conversation, and produce a consolidated response. It combines web-based research with scheme identification and historical NAV analysis using AMFI data.

> **Assignment:** Engineering Agents Program (EAG V4) — Assignment 03
> **Application type:** Standalone web application
> **Status:** Working prototype

**GitHub repository:** [Basant-Personal/EAG_V4](https://github.com/Basant-Personal/EAG_V4)

## Features

- Research Indian mutual funds using natural-language questions.
- Retrieve information such as investment objectives, expense ratios and fund characteristics from web sources.
- Identify exact mutual fund schemes using fund name, plan and option.
- Retrieve historical NAV data from AMFI and calculate absolute returns and CAGR.
- Run an iterative Gemini function-calling loop that carries conversation history and tool results forward.
- Display tool calls, arguments and results in an execution trace.
- Serve a browser-based interface through FastAPI.
- Maintain a separate frontend and backend structure.

## Architecture

FastAPI serves the frontend and exposes the research API. The Python agent uses the Google GenAI SDK to communicate with Gemini.

### Application Architecture

```mermaid
flowchart TB
    A["User"] --> B["Browser UI<br/>HTML, CSS, JavaScript"]
    B -->|"POST /research"| C["FastAPI Application<br/>backend/main.py"]
    C --> D["Agent Orchestrator<br/>backend/agent.py"]
    D -->|"Conversation history and tool declarations"| E["Google Gemini"]
```

### Agent Tool Execution Flow

```mermaid
flowchart TB
    A["Google Gemini"] -->|"Function-call request"| B["Python Tool Dispatcher"]

    B --> C["web_search"]
    B --> D["fetch_webpage"]
    B --> E["search_amfi_scheme"]
    B --> F["analyse_fund_performance"]

    C --> G["Tavily"]
    D --> H["Public Web"]
    E --> I["AMFI Latest NAV Catalogue"]
    F --> J["AMFI Historical NAV and Calculations"]

    G --> K["Tool Results"]
    H --> K
    I --> K
    J --> K

    K --> L["Conversation History Updated"]
    L --> A

    A -->|"Final response"| M["Browser UI"]
```

### Agent execution loop

1. The user submits a research question through the web interface.
2. Python sends the conversation history, system instructions and tool declarations to Gemini.
3. Gemini either returns a final response or requests one or more tools.
4. Python validates and executes the requested tool calls.
5. Tool results are recorded in the execution trace and appended to the conversation as function responses.
6. The updated conversation is sent back to Gemini, which can decide whether further tools are required.
7. The loop ends when Gemini returns a final answer or the configured maximum iteration count is reached.

Automatic function execution in the Gemini SDK is disabled. This allows the application to control tool execution and capture calls and results for display. The application records model responses, function-call requests, tool arguments and tool results; it does **not** expose private model reasoning or chain-of-thought.

## Tools

| Tool | Purpose |
|---|---|
| `web_search` | Searches the web for Indian mutual fund information, AMC factsheets, expense ratios, investment objectives and credible research sources using Tavily. |
| `fetch_webpage` | Retrieves a public webpage and extracts readable text from research sources. |
| `search_amfi_scheme` | Identifies the exact AMFI scheme using fund name, plan and option. |
| `analyse_fund_performance` | Retrieves historical AMFI NAV data and calculates absolute return and CAGR. |

### Performance calculation safeguards

- Scheme codes are obtained through AMFI scheme discovery rather than guessed by the LLM.
- Performance calculations use historical NAV data retrieved from AMFI.
- The analysis window is limited to 90 calendar days per request.
- CAGR is flagged as potentially misleading for periods shorter than one year.
- The agent is instructed to distinguish verified information from limitations and estimates.

## Technology stack

- **Language:** Python
- **Backend/API:** FastAPI and Uvicorn
- **LLM:** Google Gemini through the Google GenAI Python SDK
- **Web search:** Tavily
- **Mutual fund data:** Association of Mutual Funds in India (AMFI)
- **HTTP and page extraction:** HTTPX and BeautifulSoup
- **Data validation:** Pydantic
- **Frontend:** HTML, CSS and JavaScript
- **Testing:** pytest
- **Configuration:** python-dotenv

## Project structure

The application separates backend processing from frontend presentation.

```text
Assignment-03/
│
├── README.md
│
├── backend/
│   ├── main.py
│   ├── agent.py
│   ├── llm.py
│   ├── models.py
│   ├── requirements.txt
│   ├── .env                 # Local credentials; not committed
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── web_search.py
│   │   ├── fetch_webpage.py
│   │   ├── amfi_nav.py
│   │   └── calculate_metrics.py
│   │
│   └── tests/
│       ├── test_agent.py
│       └── test_tools.py
│
├── frontend/
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       ├── app.js
│       └── style.css
│
├── logs/
│   ├── example-01-axis-liquid-fund.md
│   ├── example-02-hdfc-flexicap.md
│   └── example-03-hdfc-vs-kotak.md
│
└── screenshots/
    ├── execution-trace.png
    └── research-result.png
```

### Component responsibilities

- **backend/** — FastAPI application, Gemini agent orchestration, LLM integration, data models and research tools.
- **frontend/** — Browser interface, HTML templates, JavaScript and CSS.
- **logs/** — Recorded LLM interactions, tool calls and research results.
- **screenshots/** — Application screenshots and demonstrations.

FastAPI serves the frontend assets from the sibling `frontend/` directory using paths configured in `backend/main.py`.

## Setup and installation

### Prerequisites

- Python 3.11 or later (use a Python version supported by the installed dependencies).
- A Google Gemini API key.
- A Tavily API key.

### 1. Clone the repository

```bash
git clone https://github.com/Basant-Personal/EAG_V4.git
cd EAG_V4/Assignments/Assignment-03/backend
```

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure API keys

Create a file named `.env` in the `backend` directory:

```text
GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Replace the placeholders with your own credentials. Do not commit `.env` or publish API keys.

## Run the application

From the `backend` directory, with the virtual environment activated:

```bash
python -m uvicorn main:app --reload
```

Open the application:

- **Web interface:** http://127.0.0.1:8000/
- **Health check:** http://127.0.0.1:8000/health
- **Interactive API documentation:** http://127.0.0.1:8000/docs

The main research endpoint is `POST /research`. It accepts a research query and returns the final answer together with the execution trace.

## Run tests

From the `backend` directory:

```bash
python -m pytest -q
```

The test suite validates agent behaviour and research tools, including NAV parsing and performance-related functionality.

## Example research workflows

The following prompts illustrate intended use. Actual results depend on data available at execution time.

### Fund information research

> Research HDFC Flexicap Fund's investment objective, portfolio characteristics and expense ratio.

Expected tool usage: `web_search` to locate credible information and AMC material, followed by `fetch_webpage` to retrieve relevant public pages.

### Historical performance analysis

> Analyse the performance of HDFC Flexicap Fund Direct Growth over the last 90 days.

Expected tool usage: `search_amfi_scheme` to identify the exact AMFI scheme code, followed by `analyse_fund_performance` to retrieve historical NAV data and calculate returns.

### Comparative research

> Compare HDFC Flexicap Fund and Kotak Multicap Fund, including expense ratios and investment objectives and compare performances.

Expected tool usage:
- `web_search` for each fund's objectives, expense ratios and relevant information.
- `fetch_webpage` to inspect relevant AMC or other credible sources.
- `search_amfi_scheme` to identify each exact Direct Growth scheme.
- `analyse_fund_performance` to calculate performance for both schemes over a consistent period.

## Demonstration Examples

These execution logs contain actual LLM interactions, tool calls, arguments and results from each run.

| Example | Demonstration | Tools used |
|---|---|---|
| [Axis Liquid Fund](logs/example-01-axis-liquid-fund.md) | Historical performance analysis, including a warning that AMFI returned a future-dated NAV. | `search_amfi_scheme`, `analyse_fund_performance`, `web_search`, `fetch_webpage` |
| [HDFC Flexi Cap Fund](logs/example-02-hdfc-flexicap.md) | Three-month absolute return and CAGR calculation for Direct Growth. | `search_amfi_scheme`, `web_search`, `analyse_fund_performance` |
| [HDFC Flexi Cap vs Kotak Multi Cap](logs/example-03-hdfc-vs-kotak.md) | Comparative research covering expense ratios, investment objectives and performance. | `web_search`, `search_amfi_scheme`, `analyse_fund_performance` |

## Limitations and considerations

- Historical NAV analysis is limited to a maximum 90-calendar-day period per request.
- CAGR for periods shorter than one year can be misleading; the application flags this limitation.
- Expense ratios, fund characteristics and other web-researched information can change. Check the source and applicable date when interpreting results.
- Historical performance does not predict future returns.
- This is an educational research prototype, not an investment-advisory service.
- Authentication, persistent user accounts, production deployment and production-grade operational monitoring are outside the current scope.

## Security

- API credentials are loaded from a local `.env` file.
- Keep `.env` out of version control and never include credentials in screenshots or execution logs.
- The webpage retrieval tool applies URL safety checks. It is intended for public webpages; production deployments should additionally use appropriate network egress controls.

## Project Demonstration

**Video:** [Watch the project demonstration](https://youtu.be/O1iCHeqNikM)

### Research Results

The application presents the research findings in a structured format.

![Mutual Fund Research Results](screenshots/research-result.png)

### Agent Execution Trace

The execution trace displays successive LLM interactions, tool calls, arguments, and tool results.

![Agent Execution Trace](screenshots/execution-trace.png)

## Author

**Basant Ray**

*Developed as part of the Engineering Agents Program (EAG V4).*
