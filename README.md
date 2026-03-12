# LearnMate

LearnMate is a full-stack AI tutoring web application designed for state board students in rural India. It prioritizes low bandwidth usage, low device power usage, and lower API cost through **Context Pruning**.

## Tech Stack
- Frontend: React + TailwindCSS (CDN)
- Backend: FastAPI
- Vector DB: FAISS
- Embeddings: Sentence Transformers (`paraphrase-MiniLM-L3-v2`) with hash fallback
- LLM: Configurable OpenAI or local fallback
- Voice: Browser speech-to-text + text-to-speech

## Core Flow
1. Teacher uploads textbook PDF.
2. Backend extracts text, detects chapters, creates 300–500 char chunks.
3. Chunks are embedded and stored in FAISS + JSON metadata.
4. Student asks a question via text or voice.
5. System retrieves top 3–5 chunks and sends only pruned context to LLM.
6. Response includes simple answer + chapter/page source.
7. Responses are cached for repeat queries.

## Project Structure
- `frontend/`: chat UI, voice button, upload + dashboard views
- `backend/`: FastAPI APIs, processing + retrieval pipeline
- `database/`: FAISS index, chunks, answer cache, metrics files

## Run Locally
### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

## API Endpoints
- `POST /api/upload` - upload textbook PDF
- `POST /api/ask` - ask question
- `GET /api/metrics` - admin metrics
- `POST /api/offline-mode` - toggle offline mode
- `GET /api/health` - health check

## Cost Optimization
Dashboard tracks:
- tokens per query
- estimated cost per query
- average token reduction vs baseline larger context

Target token reduction: 80%+
