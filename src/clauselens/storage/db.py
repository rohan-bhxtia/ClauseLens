
"""SQLite storage for uploads, analyses and questions (Day 7)."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id          TEXT PRIMARY KEY,
    filename    TEXT NOT NULL,
    path        TEXT NOT NULL,
    uploaded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS analyses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id TEXT NOT NULL REFERENCES documents(id),
    result_json TEXT NOT NULL,
    created_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS questions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id TEXT NOT NULL REFERENCES documents(id),
    question    TEXT NOT NULL,
    result_json TEXT NOT NULL,
    created_at  TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row # how sqlite gives query results back to python
    conn.execute("PRAGMA foreign_keys = ON")# an instruction that tells SQLite to enforce relationships between your database tables.

    conn.executescript(SCHEMA)#sends all the SQL commands stored inside the SCHEMA variable to SQLite and executes them.
    return conn


def add_document(conn, doc_id: str, filename: str, path: Path) -> None:
    with conn:
        conn.execute(
            "INSERT INTO documents VALUES (?, ?, ?, ?)",
            (doc_id, filename, str(path), _now()),
        )


def get_document(conn, doc_id: str) -> dict | None:
    row = conn.execute(
        "SELECT * FROM documents WHERE id = ?",
        (doc_id,),
    ).fetchone()

    return dict(row) if row else None


def save_analysis(conn, doc_id: str, result: dict) -> None:
    with conn:
        conn.execute(
            "INSERT INTO analyses (document_id, result_json, created_at) "
            "VALUES (?, ?, ?)",
            (doc_id, json.dumps(result), _now()),
        )


def latest_analysis(conn, doc_id: str) -> dict | None:
    row = conn.execute(
        "SELECT result_json FROM analyses WHERE document_id = ? "
        "ORDER BY id DESC LIMIT 1",
        (doc_id,),
    ).fetchone()

    return json.loads(row["result_json"]) if row else None


def save_question(conn, doc_id: str, question: str, result: dict) -> None:
    with conn:
        conn.execute(
            "INSERT INTO questions "
            "(document_id, question, result_json, created_at) "
            "VALUES (?, ?, ?, ?)",
            (doc_id, question, json.dumps(result), _now()),
        )
