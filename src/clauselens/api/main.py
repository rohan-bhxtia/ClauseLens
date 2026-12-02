"""HTTP API: upload, analyze, ask (Day 7)."""

import hashlib
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, Field

from clauselens import pipeline
from clauselens.config import get_settings
from clauselens.llm.cache import ResponseCache
from clauselens.llm.router import make_client
from clauselens.storage import db
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parents[3]
UPLOADS = ROOT / "data" / "uploads"
DB_PATH = ROOT / "data" / "clauselens.db"
MAX_BYTES = 10 * 1024 * 1024

app = FastAPI(title="ClauseLens", version="0.7.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_conn():
    return db.connect(DB_PATH)


@lru_cache
def get_llm():
    """Build the Gemini client, settings and cache once; reuse on every request.

    Same setup as the Day 5/6 scripts. The API key is read from .env by Settings.
    """
    settings = get_settings()
    client = make_client(settings)
    cache = ResponseCache(settings.cache_dir)
    return client, settings, cache


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


def _doc_or_404(conn, doc_id: str) -> dict:
    doc = db.get_document(conn, doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="unknown document_id")
    return doc


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/documents")
async def upload(file: UploadFile):
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="file larger than 10 MB")
    if not data.startswith(b"%PDF"):
        raise HTTPException(status_code=415, detail="only PDF files are accepted")
    doc_id = hashlib.sha256(data).hexdigest()[:16]
    conn = get_conn()
    try:
        if db.get_document(conn, doc_id) is None:
            UPLOADS.mkdir(parents=True, exist_ok=True)
            path = UPLOADS / f"{doc_id}.pdf"
            path.write_bytes(data)
            db.add_document(conn, doc_id, file.filename or "upload.pdf", path)
    finally:
        conn.close()
    return {"document_id": doc_id}


@app.post("/documents/{doc_id}/analyze")
def analyze(doc_id: str):
    conn = get_conn()
    try:
        doc = _doc_or_404(conn, doc_id)
        client, settings, cache = get_llm()
        result = pipeline.analyze_document(client, settings, cache, Path(doc["path"]))
        db.save_analysis(conn, doc_id, result)
    finally:
        conn.close()
    return result


@app.get("/documents/{doc_id}/analysis")
def get_analysis(doc_id: str):
    conn = get_conn()
    try:
        _doc_or_404(conn, doc_id)
        result = db.latest_analysis(conn, doc_id)
    finally:
        conn.close()
    if result is None:
        raise HTTPException(status_code=404, detail="not analyzed yet")
    return result


@app.post("/documents/{doc_id}/ask")
def ask(doc_id: str, body: AskRequest):
    conn = get_conn()
    try:
        doc = _doc_or_404(conn, doc_id)
        client, settings, cache = get_llm()
        checked = pipeline.ask_document(client, settings, cache,
                                        Path(doc["path"]), body.question)
        result = checked.model_dump()
        db.save_question(conn, doc_id, body.question, result)
    finally:
        conn.close()
    return result
