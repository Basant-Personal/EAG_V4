
from typing import Literal

from pydantic import BaseModel, ConfigDict


class TechnicalTerm(BaseModel):
    model_config = ConfigDict(extra="forbid")

    term: str
    definition: str


class AIResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    summary: str
    key_points: list[str]
    technical_terms: list[TechnicalTerm]
    difficulty: Literal["beginner", "intermediate", "advanced"]
