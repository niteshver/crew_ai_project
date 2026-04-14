"""
pipeline.py
-----------
Orchestrates the full Generator → Reviewer → (optional) Refine pipeline.

Flow:
  1. Generator produces draft content
  2. Reviewer evaluates it
  3. If status == "fail" → Generator re-runs with embedded feedback (one pass)
  4. Returns a PipelineResult dataclass with all three stages
"""

from dataclasses import dataclass, field

from agents.generator import run_generator
from agents.reviewer import run_reviewer
from schemas import ContentOutput, ReviewOutput


@dataclass
class PipelineResult:
    grade: int
    topic: str
    draft: ContentOutput
    review: ReviewOutput
    refined: ContentOutput | None = None

    @property
    def final_content(self) -> ContentOutput:
        """The best available content — refined if it exists, else draft."""
        return self.refined if self.refined is not None else self.draft

    @property
    def went_through_refinement(self) -> bool:
        return self.refined is not None


def run_pipeline(grade: int, topic: str) -> PipelineResult:
    """
    Execute the full agent pipeline.

    Args:
        grade: Target school grade (1–12).
        topic: Subject topic (e.g. "Types of angles").

    Returns:
        PipelineResult with draft, review, and optional refined content.
    """
    # Step 1 — Generate draft
    draft = run_generator(grade=grade, topic=topic)

    # Step 2 — Review draft
    review = run_reviewer(content=draft)

    # Step 3 — Refine once if needed
    refined: ContentOutput | None = None
    if review.status == "fail" and review.feedback:
        refined = run_generator(
            grade=grade,
            topic=topic,
            reviewer_feedback=review.feedback,
        )

    return PipelineResult(
        grade=grade,
        topic=topic,
        draft=draft,
        review=review,
        refined=refined,
    )
