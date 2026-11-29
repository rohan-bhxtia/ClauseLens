"""SQLite storage (Day 7)."""

import sqlite3

import pytest

from clauselens.storage import db


@pytest.fixture
def conn(tmp_path):
    c = db.connect(tmp_path / "test.db")
    yield c
    c.close()


def test_add_and_get_document(conn, tmp_path):
    db.add_document(conn, "abc123", "lease.pdf", tmp_path / "abc123.pdf")
    doc = db.get_document(conn, "abc123")
    assert doc["filename"] == "lease.pdf"


def test_unknown_document_is_none(conn):
    assert db.get_document(conn, "missing") is None


def test_latest_analysis_is_newest(conn, tmp_path):
    db.add_document(conn, "abc123", "lease.pdf", tmp_path / "abc123.pdf")
    db.save_analysis(conn, "abc123", {"run": 1})
    db.save_analysis(conn, "abc123", {"run": 2})
    assert db.latest_analysis(conn, "abc123") == {"run": 2}


def test_no_analysis_is_none(conn, tmp_path):
    db.add_document(conn, "abc123", "lease.pdf", tmp_path / "abc123.pdf")
    assert db.latest_analysis(conn, "abc123") is None


def test_save_question_stores_row(conn, tmp_path):
    db.add_document(conn, "abc123", "lease.pdf", tmp_path / "abc123.pdf")
    db.save_question(conn, "abc123", "Rent?", {"status": "answered"})
    rows = conn.execute("SELECT question FROM questions").fetchall()
    assert [r["question"] for r in rows] == ["Rent?"]


def test_question_for_unknown_document_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        db.save_question(conn, "missing", "Rent?", {})
