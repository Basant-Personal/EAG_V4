
"""
Pydantic models for the Mutual Fund Research Agent API.

These models define the structure of incoming research
requests and outgoing agent responses.
"""

from typing import Any

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """Request submitted by the user."""

    query: str = Field(
        ...,
        min_length=5,
        description="The mutual fund research question."
    )


class ResearchResponse(BaseModel):
    """Response returned by the research agent."""

    answer: str

    execution_trace: list[dict[str, Any]] = Field(
        default_factory=list
    )

    iterations: int | None = None

    error: str | None = None
