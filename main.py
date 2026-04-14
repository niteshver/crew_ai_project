"""
main.py  —  CLI runner for the Edu-Agent pipeline (Ollama backend).

Usage:
    python main.py --grade 4 --topic "Types of angles"
    python main.py --grade 7 --topic "Photosynthesis" --model mistral
    python main.py --grade 5 --topic "Water cycle" --ollama-url http://192.168.1.10:11434
"""

import argparse
import json
import os
import sys

from dotenv import load_dotenv
load_dotenv()


def main():
    parser = argparse.ArgumentParser(description="Edu-Agent: CrewAI + Ollama Pipeline")
    parser.add_argument("--grade", type=int, default=4)
    parser.add_argument("--topic", type=str, default="Types of angles")
    parser.add_argument("--model", type=str, default=None, help="Ollama model name (e.g. llama3.2, mistral)")
    parser.add_argument("--ollama-url", type=str, default=None, help="Ollama base URL (default: http://localhost:11434)")
    args = parser.parse_args()

    if args.model:
        os.environ["MODEL"] = args.model
    if args.ollama_url:
        os.environ["OLLAMA_BASE_URL"] = args.ollama_url

    model = os.getenv("MODEL", "llama3.2")
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    print(f"\n{'='*60}")
    print(f"  Edu-Agent Pipeline")
    print(f"  Grade: {args.grade}  |  Topic: {args.topic}")
    print(f"  Model: {model} @ {ollama_url}")
    print(f"{'='*60}\n")

    from pipeline import run_pipeline

    print("⏳ Running generator → reviewer pipeline …\n")
    result = run_pipeline(grade=args.grade, topic=args.topic)

    print("📝 DRAFT CONTENT")
    print("-" * 40)
    print(f"Explanation:\n{result.draft.explanation}\n")
    for i, mcq in enumerate(result.draft.mcqs, 1):
        print(f"  {i}. {mcq.question}")
        for opt in mcq.options:
            marker = "✓" if opt == mcq.answer else " "
            print(f"     [{marker}] {opt}")

    print(f"\n🔍 REVIEW  →  {result.review.status.upper()}")
    for fb in result.review.feedback:
        print(f"  - {fb}")

    if result.refined:
        print("\n✨ REFINED CONTENT")
        print("-" * 40)
        print(f"Explanation:\n{result.refined.explanation}\n")
        for i, mcq in enumerate(result.refined.mcqs, 1):
            print(f"  {i}. {mcq.question}")
            for opt in mcq.options:
                marker = "✓" if opt == mcq.answer else " "
                print(f"     [{marker}] {opt}")
    else:
        print("\n✅ Passed review — no refinement needed.")

    out = {
        "grade": result.grade,
        "topic": result.topic,
        "draft": result.draft.model_dump(),
        "review": result.review.model_dump(),
        "refined": result.refined.model_dump() if result.refined else None,
    }
    with open("pipeline_output.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\n💾 Output saved to pipeline_output.json")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
