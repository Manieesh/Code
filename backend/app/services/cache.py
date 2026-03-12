from __future__ import annotations

from .storage import load_cache, save_cache


def get_cached_answer(question: str):
    cache = load_cache()
    return cache.get(question.strip().lower())


def cache_answer(question: str, answer_payload: dict) -> None:
    cache = load_cache()
    cache[question.strip().lower()] = answer_payload
    save_cache(cache)
