"""
agents/reviewer.py
------------------
CrewAI Reviewer Agent — evaluates Generator output against three criteria:
  1. Age-appropriateness
  2. Conceptual correctness
  3. Clarity

LLM backend: Ollama (local) via LiteLLM.
"""

import json
import os
import re

from crewai import Agent, Task, Crew, Process
from dotenv import load_dotenv

from schemas import ContentOutput, ReviewOutput

load_dotenv()

MODEL = os.getenv("MODEL", "llama3.2")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

LLM_MODEL = f"ollama/{MODEL}"


def build_reviewer_agent() -> Agent:
    return Agent(
        role="Educational Content Reviewer",
        goal=(
            "Rigorously evaluate educational content for age-appropriateness, "
            "conceptual correctness, and clarity. Provide specific, actionable "
            "feedback for anything that falls short."
        ),
        backstory=(
            "You are a seasoned education quality assessor who has reviewed "
            "thousands of lesson plans and textbook excerpts. You have a sharp "
            "eye for language that is too advanced for a target grade level, "
            "and for MCQs that test the wrong concept."
        ),
        llm=LLM_MODEL,
        verbose=False,
        allow_delegation=False,
    )


def build_reviewer_task(agent: Agent, content: ContentOutput) -> Task:
    content_json = content.model_dump_json(indent=2)

    description = f"""
Review the following educational content for a Grade {content.grade} student on "{content.topic}".

CONTENT:
{content_json}

Evaluate against these criteria:
1. Age-appropriateness — Is language/vocabulary right for Grade {content.grade}?
2. Conceptual correctness — Are all facts and MCQ answers correct?
3. Clarity — Is the explanation clear? Do MCQs test what was explained?

Rules:
- ALL criteria met → status "pass", empty feedback list
- ANY criterion fails → status "fail", list specific actionable issues

Return ONLY a valid JSON object. No markdown, no extra text.

{{
  "status": "pass",
  "feedback": []
}}

or

{{
  "status": "fail",
  "feedback": ["specific issue 1", "specific issue 2"]
}}
"""
    return Task(
        description=description,
        expected_output='Valid JSON with "status" ("pass" or "fail") and "feedback" list.',
        agent=agent,
    )


def run_reviewer(content: ContentOutput) -> ReviewOutput:
    """Run the reviewer agent and return a validated ReviewOutput."""
    agent = build_reviewer_agent()
    task = build_reviewer_task(agent, content)

    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        verbose=False,
    )

    raw: str = crew.kickoff()
    clean = re.sub(r"```(?:json)?", "", str(raw)).strip().strip("`").strip()
    data = json.loads(clean)
    return ReviewOutput(**data)
