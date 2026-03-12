from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, File, UploadFile

from ..models.schemas import AskRequest, AskResponse, MetricsResponse, OfflineModeRequest, UploadResponse
from ..services.pipeline import ask_question, get_metrics, ingest_textbook, set_offline_mode

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "service": "LearnMate API"}


@router.post("/upload", response_model=UploadResponse)
async def upload_textbook(file: UploadFile = File(...)):
    uploads_dir = Path("data/uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    destination = uploads_dir / file.filename
    destination.write_bytes(await file.read())
    return ingest_textbook(destination, file.filename)


@router.post("/ask", response_model=AskResponse)
def ask(data: AskRequest):
    return ask_question(data.question, data.top_k)


@router.get("/metrics", response_model=MetricsResponse)
def metrics():
    return get_metrics()


@router.post("/offline-mode")
def offline_mode(data: OfflineModeRequest):
    return set_offline_mode(data.enabled)
