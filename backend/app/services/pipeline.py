from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from .cache import cache_answer, get_cached_answer
from .embeddings import embed_query, embed_texts
from .llm import estimate_cost_inr, estimate_tokens, generate_answer
from .pdf_processor import parse_pdf
from .storage import load_chunks, load_metrics, save_chunks, save_metrics
from .vector_store import vector_store


BASELINE_CONTEXT_CHARS = 8000


def ingest_textbook(pdf_path: Path, textbook_name: str) -> dict:
    parsed = parse_pdf(pdf_path)
    if not parsed:
        return {"textbook_name": textbook_name, "chunks_indexed": 0, "chapters_detected": 0}

    chunks = load_chunks()
    new_records = []
    for p in parsed:
        new_records.append(
            {
                "id": str(uuid4()),
                "text": p.text,
                "metadata": {"chapter": p.chapter, "page": p.page, "textbook": textbook_name},
            }
        )

    embeddings = embed_texts([r["text"] for r in new_records])
    vector_store.load(embeddings.shape[1])
    vector_store.add(embeddings)

    chunks.extend(new_records)
    save_chunks(chunks)

    chapters = len(set(r["metadata"]["chapter"] for r in new_records))
    metrics = load_metrics()
    metrics["uploaded_textbooks"] += 1
    metrics["indexed_chunks"] = len(chunks)
    save_metrics(metrics)

    return {
        "textbook_name": textbook_name,
        "chunks_indexed": len(new_records),
        "chapters_detected": chapters,
    }


def ask_question(question: str, top_k: int) -> dict:
    metrics = load_metrics()
    cached = get_cached_answer(question)
    if cached:
        metrics["student_queries"] += 1
        metrics["cached_responses"] += 1
        save_metrics(metrics)
        return {**cached, "cache_hit": True}

    chunks = load_chunks()
    if not chunks:
        return {
            "answer": "No textbook is indexed yet. Please upload a textbook first.",
            "source": [],
            "tokens_used": 0,
            "estimated_cost_inr": 0.0,
            "cache_hit": False,
            "token_reduction_percent": 0.0,
        }

    query_embedding = embed_query(question)
    vector_store.load(query_embedding.shape[0])
    _scores, indices = vector_store.search(query_embedding, top_k=top_k)
    context_chunks = [chunks[i] for i in indices if i >= 0 and i < len(chunks)]
    if not context_chunks:
        context_chunks = chunks[:top_k]

    answer = generate_answer(question, context_chunks)
    context_str = "\n".join(c["text"] for c in context_chunks)
    pruned_tokens = estimate_tokens(question + context_str)
    baseline_tokens = estimate_tokens(question + (context_str * max(1, BASELINE_CONTEXT_CHARS // max(1, len(context_str)))))
    reduction = round(max(0, (1 - (pruned_tokens / max(1, baseline_tokens))) * 100), 2)

    payload = {
        "answer": answer,
        "source": [
            {
                "chapter": c["metadata"]["chapter"],
                "page": c["metadata"]["page"],
                "excerpt": c["text"][:180],
            }
            for c in context_chunks
        ],
        "tokens_used": pruned_tokens,
        "estimated_cost_inr": estimate_cost_inr(pruned_tokens),
        "cache_hit": False,
        "token_reduction_percent": reduction,
    }

    cache_answer(question, payload)

    metrics["student_queries"] += 1
    metrics["total_tokens"] += pruned_tokens
    metrics["total_cost_inr"] = round(metrics["total_cost_inr"] + payload["estimated_cost_inr"], 4)
    metrics["token_reduction_samples"].append(reduction)
    save_metrics(metrics)

    return payload


def get_metrics() -> dict:
    metrics = load_metrics()
    samples = metrics.get("token_reduction_samples", [])
    metrics["avg_token_reduction_percent"] = round(sum(samples) / len(samples), 2) if samples else 0.0
    metrics.pop("token_reduction_samples", None)
    return metrics


def set_offline_mode(enabled: bool) -> dict:
    metrics = load_metrics()
    metrics["offline_mode_enabled"] = enabled
    save_metrics(metrics)
    return {"offline_mode_enabled": enabled}
