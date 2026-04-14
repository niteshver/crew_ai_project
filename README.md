# 🎓 Edu-Agent — CrewAI + LiteLLM + Ollama

An AI agent pipeline for generating grade-appropriate educational content,
running **entirely locally** with Ollama — no API key required.

## Architecture

```
Input (grade, topic)
      │
      ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│ Generator Agent │──▶  │ Reviewer Agent   │─fail▶│ Generator Agent │
│ (draft content) │     │ pass/fail+why    │     │ (refined draft) │
└─────────────────┘     └──────────────────┘     └─────────────────┘
      │                         │                        │
      └─────────── CrewAI ──────────────────────────────┘
                         LiteLLM → Ollama (local)
```

## Project Structure

```
edu_agent/
├── agents/
│   ├── generator.py     # CrewAI Generator Agent
│   └── reviewer.py      # CrewAI Reviewer Agent
├── ui/
│   └── app.py           # Streamlit UI
├── pipeline.py          # Orchestration + refinement loop
├── schemas.py           # Pydantic I/O schemas
├── main.py              # CLI runner
├── requirements.txt
└── .env.example
```

## Prerequisites

1. **Install Ollama**: https://ollama.com/download
2. **Pull a model**:
   ```bash
   ollama pull llama3.2
   # or: ollama pull mistral / gemma2 / phi3 / llama3.2.1:8b
   ```
3. **Start Ollama** (usually auto-starts, or run `ollama serve`)

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Copy config (no API key needed!)
cp .env.example .env

# Run the Streamlit UI
streamlit run ui/app.py

# OR run via CLI
python main.py --grade 4 --topic "Types of angles"
python main.py --grade 7 --topic "Photosynthesis" --model mistral
```

## Recommended Models

| Model            | Pull command              | Notes                  |
|------------------|---------------------------|------------------------|
| `llama3.2`         | `ollama pull llama3.2`      | Best overall quality   |
| `llama3.2.1:8b`    | `ollama pull llama3.2.1:8b` | Good quality, fast     |
| `mistral`        | `ollama pull mistral`     | Fast, good reasoning   |
| `gemma2`         | `ollama pull gemma2`      | Good for education     |
| `phi3`           | `ollama pull phi3`        | Lightweight            |

## Environment Variables

| Variable          | Default                    | Description              |
|-------------------|----------------------------|--------------------------|
| `MODEL`           | `llama3.2`                   | Ollama model name        |
| `OLLAMA_BASE_URL` | `http://localhost:11434`   | Ollama server URL        |

## Agents

### Generator Agent
- Drafts a grade-appropriate explanation + 4 MCQs
- If reviewer returns `fail`: re-runs with feedback embedded (1 pass max)

### Reviewer Agent
- Evaluates: age-appropriateness, conceptual correctness, clarity
- Returns `{ status: "pass"|"fail", feedback: [...] }`
