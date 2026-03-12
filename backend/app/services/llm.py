from __future__ import annotations

import os
from typing import List

PROMPT_TEMPLATE = (
    "You are a helpful tutor explaining school textbook concepts. "
    "Answer the student's question clearly using only the provided context. "
    "Explain in simple language suitable for school students."
)


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def estimate_cost_inr(tokens: int, per_1k_inr: float = 0.5) -> float:
    return round((tokens / 1000) * per_1k_inr, 4)


def generate_answer(question: str, context_chunks: List[dict]) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    context = "\n".join(
        f"[{c['metadata']['chapter']} p.{c['metadata']['page']}] {c['text']}" for c in context_chunks
    )

    if api_key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[
                    {"role": "system", "content": PROMPT_TEMPLATE},
                    {
                        "role": "user",
                        "content": f"Question: {question}\n\nContext:\n{context}",
                    },
                ],
                temperature=0.2,
                max_tokens=180,
            )
            return response.choices[0].message.content or "No answer generated."
        except Exception:
            pass

    # Low-cost local fallback summary
    short = context_chunks[0]["text"][:450] if context_chunks else ""
    return (
        f"{question.strip()} means this: {short}. "
        "In simple words, this concept describes how things work in real life. "
        "Focus on the definition, process, and one daily example to remember it. "
        "Revise the key terms from your chapter for better marks."
    )
