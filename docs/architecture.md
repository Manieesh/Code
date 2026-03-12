# LearnMate Architecture Diagram

```text
Student
  ↓
Question (Text/Voice)
  ↓
Embedding Generator
  ↓
FAISS Vector Search
  ↓
Context Pruning (Top 3–5 chunks)
  ↓
LLM (small prompt only)
  ↓
Answer + Source
  ↓
Cache Store
```

Offline mode keeps embeddings/vector search/cached answers available locally and only calls LLM when internet is available.
