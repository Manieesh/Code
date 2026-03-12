from __future__ import annotations

import json
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[3]
DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(exist_ok=True)

CHUNKS_FILE = DB_DIR / "chunks.json"
CACHE_FILE = DB_DIR / "answer_cache.json"
METRICS_FILE = DB_DIR / "metrics.json"
FAISS_INDEX_FILE = DB_DIR / "faiss.index"


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def _write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_chunks() -> list[dict]:
    return _read_json(CHUNKS_FILE, [])


def save_chunks(chunks: list[dict]) -> None:
    _write_json(CHUNKS_FILE, chunks)


def load_cache() -> dict[str, dict]:
    return _read_json(CACHE_FILE, {})


def save_cache(cache: dict[str, dict]) -> None:
    _write_json(CACHE_FILE, cache)


def load_metrics() -> dict:
    default = {
        "uploaded_textbooks": 0,
        "indexed_chunks": 0,
        "student_queries": 0,
        "cached_responses": 0,
        "total_tokens": 0,
        "total_cost_inr": 0.0,
        "token_reduction_samples": [],
        "offline_mode_enabled": False,
    }
    return _read_json(METRICS_FILE, default)


def save_metrics(metrics: dict) -> None:
    _write_json(METRICS_FILE, metrics)
