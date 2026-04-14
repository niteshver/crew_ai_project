"""
schemas.py — Pydantic models for structured agent I/O.

Generator  →  ContentOutput
Reviewer   →  ReviewOutput
"""

from typing import List, Literal
from pydantic import BaseModel, Field


class MCQ(BaseModel):
    question: str
    options: List[str] = Field(..., min_length=4, max_length=4)
    answer: str  # one of the option strings, e.g. "A. Right angle"


class ContentOutput(BaseModel):
    grade: int
    topic: str
    explanation: str
    mcqs: List[MCQ] = Field(..., min_length=3, max_length=5)


class ReviewOutput(BaseModel):
    status: Literal["pass", "fail"]
    feedback: List[str]
