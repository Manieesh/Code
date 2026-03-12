from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class ChunkMetadata(BaseModel):
    chapter: str
    page: int


class ChunkRecord(BaseModel):
    id: str
    text: str
    metadata: ChunkMetadata


class UploadResponse(BaseModel):
    textbook_name: str
    chunks_indexed: int
    chapters_detected: int


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=4, ge=3, le=5)


class SourceRef(BaseModel):
    chapter: str
    page: int
    excerpt: str


class AskResponse(BaseModel):
    answer: str
    source: List[SourceRef]
    tokens_used: int
    estimated_cost_inr: float
    cache_hit: bool
    token_reduction_percent: float


class MetricsResponse(BaseModel):
    uploaded_textbooks: int
    indexed_chunks: int
    student_queries: int
    cached_responses: int
    total_tokens: int
    total_cost_inr: float
    avg_token_reduction_percent: float
    offline_mode_enabled: bool


class OfflineModeRequest(BaseModel):
    enabled: bool


class VoiceRequest(BaseModel):
    transcript: Optional[str] = None
