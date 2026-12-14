"""Structured output schema + validation (grounding check)."""
from enum import Enum
from typing import List
from pydantic import BaseModel, Field, model_validator


class Status(str, Enum):
    ANSWERED = "answered"
    NO_ANSWER = "no_answer"      # question not covered by approved documents
    BLOCKED = "blocked"          # unsafe input (prompt injection etc.)
    INVALID = "invalid_input"    # empty / too long / non-text


class Citation(BaseModel):
    chunk_id: str
    document: str
    section: str
    snippet: str


class Answer(BaseModel):
    status: Status
    answer: str
    citations: List[Citation] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    notes: List[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def answered_needs_citations(self):
        # Hallucination control: an answer without a source is not allowed.
        if self.status == Status.ANSWERED and not self.citations:
            raise ValueError("answered responses must contain at least one citation")
        return self


class AskRequest(BaseModel):
    question: str
