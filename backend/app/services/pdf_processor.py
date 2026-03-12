from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List

from pypdf import PdfReader


@dataclass
class ParsedChunk:
    text: str
    chapter: str
    page: int


CHAPTER_RE = re.compile(r"^(chapter|unit|lesson)\s+\d+", re.IGNORECASE)


def extract_text_with_pages(pdf_path: Path) -> list[tuple[int, str]]:
    reader = PdfReader(str(pdf_path))
    pages: list[tuple[int, str]] = []
    for i, page in enumerate(reader.pages, start=1):
        pages.append((i, (page.extract_text() or "").strip()))
    return pages


def detect_chapter(line: str, current: str) -> str:
    cleaned = line.strip()
    if not cleaned:
        return current
    if CHAPTER_RE.match(cleaned) or cleaned.isupper() and len(cleaned.split()) <= 8:
        return cleaned[:120]
    return current


def split_into_chunks(text: str, min_chars: int = 300, max_chars: int = 500) -> List[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", normalized)
    chunks: List[str] = []
    current = ""
    for sentence in sentences:
        if len(current) + len(sentence) + 1 <= max_chars:
            current = f"{current} {sentence}".strip()
            continue

        if current:
            chunks.append(current)
            current = sentence
        else:
            for i in range(0, len(sentence), max_chars):
                chunks.append(sentence[i : i + max_chars])

    if current:
        chunks.append(current)

    merged: List[str] = []
    buffer = ""
    for chunk in chunks:
        if len(chunk) < min_chars and buffer:
            buffer = f"{buffer} {chunk}".strip()
            if len(buffer) >= min_chars:
                merged.append(buffer)
                buffer = ""
        else:
            if buffer:
                merged.append(buffer)
                buffer = ""
            merged.append(chunk)
    if buffer:
        merged.append(buffer)

    return merged


def parse_pdf(pdf_path: Path) -> list[ParsedChunk]:
    page_text = extract_text_with_pages(pdf_path)
    chapter = "General"
    parsed: list[ParsedChunk] = []

    for page_num, text in page_text:
        if not text:
            continue
        first_line = text.splitlines()[0] if text.splitlines() else ""
        chapter = detect_chapter(first_line, chapter)
        for chunk in split_into_chunks(text):
            parsed.append(ParsedChunk(text=chunk, chapter=chapter, page=page_num))

    return parsed
