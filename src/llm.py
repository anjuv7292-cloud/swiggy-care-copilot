
from pathlib import Path
import re

from typer import prompt

from src.rag import hybrid_retrieve


PROMPT_PATH = Path("prompts/system_prompt.md")


def load_system_prompt():
    """Load the system instructions."""
    return PROMPT_PATH.read_text(encoding="utf-8")


def build_prompt(query, chunks, history=None):
    """Build a prompt using retrieved policy chunks and conversation history."""

    system_prompt = load_system_prompt()

    context_parts = []

    for chunk in chunks:
        policy_id = chunk["policy_id"]

        if isinstance(policy_id, list):
            source_tag = ", ".join(policy_id)
        else:
            source_tag = policy_id

        context_parts.append(
            f"[{source_tag}]\n{chunk['text']}"
        )

    if history:
        context_parts.append(f"[MEMORY]\n{history}")

    if context_parts:
        context = "\n\n".join(context_parts)
    else:
        context = "[INSUFFICIENT_CONTEXT]"

    return f"""
{system_prompt}

## Question
{query}

## Context
{context}

## Instructions
Answer only using the supplied context.
If the context is insufficient, return exactly:
No policy found for this question.
"""



def mock_llm(prompt):
    """Generate a deterministic answer using policy context only."""

    context_start = prompt.rfind("## Context\n")

    if context_start == -1:
        return "No policy found for this question."

    context_start += len("## Context\n")

    instructions_start = prompt.find(
        "\n## Instructions",
        context_start
    )

    if instructions_start == -1:
        return "No policy found for this question."

    context = prompt[context_start:instructions_start].strip()

    if not context or "[INSUFFICIENT_CONTEXT]" in context:
        return "No policy found for this question."

    policy_match = re.search(
        r"\[(P\d{2})\]\s*\n(.*?)(?=\n\n\[|\Z)",
        context,
        re.DOTALL
    )

    if not policy_match:
        return "No policy found for this question."

    source_tag = policy_match.group(1)
    policy_text = policy_match.group(2).strip()

    return (
        f"Answer: {policy_text}\n\n"
        f"Source: [{source_tag}]"
    )


def answer(query, history=None):
    """Retrieve relevant policies and generate a grounded answer."""

    chunks = hybrid_retrieve(query, k=3)

    if not chunks:
        return "No policy found for this question."

    # Temporary threshold; Task 6 will calibrate this using evaluation.
    MIN_SCORE = 0.25  # Calibrated using hybrid retrieval scores.

    if chunks[0]["score"] < MIN_SCORE:
        prompt_chunks = []
    else:
        prompt_chunks = chunks[:1]

    prompt = build_prompt(
        query=query,
        chunks=prompt_chunks,
        history=history
    )

    return mock_llm(prompt)
