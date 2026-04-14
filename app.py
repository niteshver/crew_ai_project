"""
ui/app.py  —  Streamlit front-end for the Edu-Agent pipeline.

Run with:
    streamlit run ui/app.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from pipeline import run_pipeline, PipelineResult
from schemas import ContentOutput

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Edu-Agent · CrewAI + Ollama",
    page_icon="🎓",
    layout="wide",
)

st.markdown("""
<style>
  .block-container { padding-top: 2rem; }
  .agent-card {
    background: #f8f9fb;
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
    border: 1px solid #e2e8f0;
  }
  .agent-header { font-size: 1rem; font-weight: 700; letter-spacing: 0.02em; margin-bottom: 0.6rem; }
  .pass-badge { display: inline-block; background: #d1fae5; color: #065f46; border-radius: 6px; padding: 2px 10px; font-weight: 700; font-size: 0.85rem; }
  .fail-badge { display: inline-block; background: #fee2e2; color: #991b1b; border-radius: 6px; padding: 2px 10px; font-weight: 700; font-size: 0.85rem; }
  .mcq-opt { margin-left: 1rem; color: #374151; }
  .mcq-ans { margin-left: 1rem; color: #059669; font-weight: 600; }
  .step-connector { text-align: center; font-size: 1.5rem; color: #94a3b8; margin: 0.2rem 0; }
  .ollama-pill { display: inline-block; background: #ede9fe; color: #5b21b6; border-radius: 20px; padding: 3px 12px; font-size: 0.8rem; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────

def render_content(content: ContentOutput, header: str, color: str = "#4f46e5"):
    st.markdown(f'<div class="agent-card"><div class="agent-header" style="color:{color};">{header}</div></div>', unsafe_allow_html=True)
    st.markdown(f"**📝 Explanation**\n\n{content.explanation}")
    st.divider()
    st.markdown("**❓ MCQs**")
    for i, mcq in enumerate(content.mcqs, 1):
        st.markdown(f"**{i}. {mcq.question}**")
        for opt in mcq.options:
            if opt == mcq.answer:
                st.markdown(f"<div class='mcq-ans'>✅ {opt}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='mcq-opt'>{opt}</div>", unsafe_allow_html=True)
        st.write("")

def render_review(result: PipelineResult):
    review = result.review
    badge = "<span class='pass-badge'>✅ PASS</span>" if review.status == "pass" else "<span class='fail-badge'>❌ FAIL</span>"
    st.markdown(f'<div class="agent-card"><div class="agent-header" style="color:#d97706;">🔍 Reviewer Agent &nbsp; {badge}</div></div>', unsafe_allow_html=True)
    if review.feedback:
        st.markdown("**Feedback:**")
        for fb in review.feedback:
            st.markdown(f"- {fb}")
    else:
        st.markdown("*No issues found — content passed all criteria.*")

# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/graduation-cap.png", width=72)
    st.title("Edu-Agent")
    st.markdown("<span class='ollama-pill'>🦙 Ollama · CrewAI</span>", unsafe_allow_html=True)
    st.divider()

    grade = st.slider("📚 Grade Level", min_value=1, max_value=12, value=4)
    topic = st.text_input("🏷️ Topic", value="Types of angles")

    st.divider()
    st.markdown("**🦙 Ollama Settings**")
    ollama_url = st.text_input("Ollama Base URL", value="http://localhost:11434")
    model = st.text_input(
        "Model name",
        value="llama3.2",
        help="Must be pulled in Ollama. E.g. llama3.2, mistral, gemma2, phi3"
    )
    st.caption("Run `ollama pull llama3.2` if you haven't already.")

    run_btn = st.button("▶️ Run Pipeline", type="primary", use_container_width=True)

# ── Main ──────────────────────────────────────────────────────────────────────

st.title("🎓 Educational Content Agent Pipeline")
st.markdown(
    "**CrewAI** agents · **LiteLLM** → **Ollama** (local) · **Streamlit** UI"
)

st.code(
    "Generator Agent  →  Reviewer Agent  →  [Refine if fail]",
    language=None,
)
st.divider()

if run_btn:
    os.environ["MODEL"] = model
    os.environ["OLLAMA_BASE_URL"] = ollama_url

    if not topic.strip():
        st.error("Please enter a topic.")
        st.stop()

    with st.spinner(f"🦙 Running pipeline with `{model}` — this may take a minute …"):
        try:
            result = run_pipeline(grade=int(grade), topic=topic.strip())
        except Exception as exc:
            st.error(f"Pipeline error: {exc}")
            st.exception(exc)
            st.stop()

    st.success("✅ Pipeline complete!")

    render_content(
        result.draft,
        f"📝 Generator Agent — Draft  (Grade {result.grade} · {result.topic})",
        color="#4f46e5",
    )
    st.markdown("<div class='step-connector'>⬇️</div>", unsafe_allow_html=True)
    render_review(result)

    if result.went_through_refinement and result.refined:
        st.markdown("<div class='step-connector'>⬇️</div>", unsafe_allow_html=True)
        render_content(
            result.refined,
            f"✨ Generator Agent — Refined  (Grade {result.grade} · {result.topic})",
            color="#059669",
        )
        st.info("ℹ️ Content was revised once based on reviewer feedback.")
    else:
        st.success("✅ No refinement needed — content passed on the first attempt.")

    with st.expander("📦 Raw JSON output"):
        st.json({
            "draft": result.draft.model_dump(),
            "review": result.review.model_dump(),
            "refined": result.refined.model_dump() if result.refined else None,
        })
else:
    st.info("👈 Set grade, topic, and Ollama model in the sidebar, then click **Run Pipeline**.")
