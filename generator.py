"""
agents/generator.py
-------------------
CrewAI Generator Agent — drafts educational content for a grade + topic.

LLM backend: Ollama (local) via LiteLLM.
Model is configured via the MODEL env-var (e.g. llama3.2, mistral, gemma2).
"""

import json
import os
import re

from crewai import Agent, Task, Crew, Process
from dotenv import load_dotenv

from schemas import ContentOutput

load_dotenv()

MODEL = os.getenv("MODEL", "llama3.2")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# LiteLLM Ollama model string format
LLM_MODEL = f"ollama/{MODEL}"


def build_generator_agent() -> Agent:
    return Agent(
        role="Educational Content Generator",
        goal=(
            "Generate age-appropriate, conceptually correct educational content "
            "(explanation + MCQs) for a given school grade and topic."
        ),
        backstory=(
            "You are an expert curriculum designer with 15 years of experience "
            "writing learning materials for K-12 students. You know exactly how "
            "to pitch language and complexity to each grade level."
        ),
        llm=LLM_MODEL,
        verbose=False,
        allow_delegation=False,
    )


def build_generator_task(
    agent: Agent,
    grade: int,
    topic: str,
    reviewer_feedback: list[str] | None = None,
) -> Task:
    feedback_block = ""
    if reviewer_feedback:
        bullet_feedback = "\n".join(f"  - {f}" for f in reviewer_feedback)
        feedback_block = (
            f"\n\nA reviewer evaluated a previous draft and found these issues. "
            f"Address EVERY point:\n{bullet_feedback}"
        )

    description = f"""
Generate educational content for a Grade {grade} student on the topic: "{topic}".{feedback_block}

Requirements:
- Explanation: 3-5 sentences. Language and vocabulary MUST suit Grade {grade}.
- MCQs: exactly 4 multiple-choice questions with options A/B/C/D.
  Each question tests a concept from the explanation.
  The answer field must match one of the option strings exactly.
- Return ONLY a valid JSON object — no markdown fences, no extra text.

JSON schema to follow exactly:
{{
  "grade": {grade},
  "topic": "{topic}",
  "explanation": "...",
  "mcqs": [
    {{
      "question": "...",
      "options": ["A. ...", "B. ...", "C. ...", "D. ..."],
      "answer": "A. ..."
    }}
  ]
}}
"""
    return Task(
        description=description,
        expected_output="A valid JSON object matching the schema above. No markdown, no extra text.",
        agent=agent,
    )


def run_generator(
    grade: int,
    topic: str,
    reviewer_feedback: list[str] | None = None,
) -> ContentOutput:
    """Run the generator agent and return a validated ContentOutput."""
    agent = build_generator_agent()
    task = build_generator_task(agent, grade, topic, reviewer_feedback)

    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        verbose=False,
    )

    raw: str = crew.kickoff()
    clean = re.sub(r"```(?:json)?", "", str(raw)).strip().strip("`").strip()
    data = json.loads(clean)
    return ContentOutput(**data)
