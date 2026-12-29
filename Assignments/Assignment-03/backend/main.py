
"""
FastAPI application for the Mutual Fund Research Agent.

Exposes an API endpoint that accepts a research question,
runs the agent, and returns its answer and execution trace.
"""

from pathlib import Path

from agent import run_agent
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from models import ResearchRequest, ResearchResponse

# Create the FastAPI application.
app = FastAPI(
    title="Mutual Fund Research Agent",
    description="Agentic AI research assistant for Indian mutual funds.",
    version="1.0.0"
)
# Resolve backend and frontend directories.
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"

# Serve CSS and JavaScript files.
app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR / "static"),
    name="static"
)


@app.get("/")
def home():
    """Serve the application's homepage."""

    return FileResponse(FRONTEND_DIR / "templates" / "index.html")

@app.get("/health")
def health_check():
    """Check whether the API server is running."""

    return {
        "status": "healthy",
        "application": "Mutual Fund Research Agent"
    }


@app.post("/research", response_model=ResearchResponse)
def research(request: ResearchRequest):
    """
    Accept a research question and execute the agent.

    Returns the final answer and complete execution trace.
    """

    try:
        result = run_agent(request.query)

        return ResearchResponse(
            answer=result.get("answer", ""),
            execution_trace=result.get("execution_trace", []),
            iterations=result.get("iterations"),
            error=result.get("error")
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Research execution failed: {exc}"
        ) from exc
