
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from clauselens.api import main


@pytest.fixture
def client():
    return TestClient(main.app)


@pytest.fixture
def mock_conn(monkeypatch):
    conn = MagicMock()
    monkeypatch.setattr(main, "get_conn", lambda: conn)
    return conn


# -------------------------
# HEALTH
# -------------------------

def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# -------------------------
# UPLOAD
# -------------------------

def test_upload_success(client, monkeypatch, tmp_path):
    conn = MagicMock()

    monkeypatch.setattr(main, "get_conn", lambda: conn)
    monkeypatch.setattr(main, "UPLOADS", tmp_path)
    monkeypatch.setattr(main.db, "get_document", lambda conn, doc_id: None)

    add_document = MagicMock()
    monkeypatch.setattr(main.db, "add_document", add_document)

    pdf_content = b"%PDF-1.4 test document"

    response = client.post(
        "/documents",
        files={"file": ("lease.pdf", pdf_content, "application/pdf")}
    )

    assert response.status_code == 200
    assert "document_id" in response.json()
    assert add_document.called
    conn.close.assert_called_once()


def test_upload_rejects_non_pdf(client):
    response = client.post(
        "/documents",
        files={"file": ("test.txt", b"hello", "text/plain")}
    )

    assert response.status_code == 415


def test_upload_rejects_large_file(client):
    large_file = b"%PDF" + b"a" * (10 * 1024 * 1024)

    response = client.post(
        "/documents",
        files={"file": ("large.pdf", large_file, "application/pdf")}
    )

    assert response.status_code == 413


# -------------------------
# ANALYZE
# -------------------------

def test_analyze_success(client, monkeypatch, mock_conn):
    document = {"path": "/tmp/lease.pdf"}

    monkeypatch.setattr(
        main,
        "_doc_or_404",
        lambda conn, doc_id: document
    )

    monkeypatch.setattr(
        main,
        "get_llm",
        lambda: ("client", "settings", "cache")
    )

    expected_result = {"status": "completed"}

    analyze = MagicMock(return_value=expected_result)
    monkeypatch.setattr(main.pipeline, "analyze_document", analyze)

    save = MagicMock()
    monkeypatch.setattr(main.db, "save_analysis", save)

    response = client.post("/documents/123/analyze")

    assert response.status_code == 200
    assert response.json() == expected_result
    assert analyze.called
    assert save.called


def test_analyze_unknown_document(client, monkeypatch, mock_conn):
    def raise_404(conn, doc_id):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="unknown document_id")

    monkeypatch.setattr(main, "_doc_or_404", raise_404)

    response = client.post("/documents/unknown/analyze")

    assert response.status_code == 404


# -------------------------
# GET ANALYSIS
# -------------------------

def test_get_analysis_success(client, monkeypatch, mock_conn):
    monkeypatch.setattr(main, "_doc_or_404", lambda conn, doc_id: {})

    expected_result = {"status": "completed"}

    monkeypatch.setattr(
        main.db,
        "latest_analysis",
        lambda conn, doc_id: expected_result
    )

    response = client.get("/documents/123/analysis")

    assert response.status_code == 200
    assert response.json() == expected_result


def test_get_analysis_not_available(client, monkeypatch, mock_conn):
    monkeypatch.setattr(main, "_doc_or_404", lambda conn, doc_id: {})

    monkeypatch.setattr(
        main.db,
        "latest_analysis",
        lambda conn, doc_id: None
    )

    response = client.get("/documents/123/analysis")

    assert response.status_code == 404


# -------------------------
# ASK
# -------------------------

def test_ask_success(client, monkeypatch, mock_conn):
    document = {"path": "/tmp/lease.pdf"}

    monkeypatch.setattr(main, "_doc_or_404", lambda conn, doc_id: document)

    monkeypatch.setattr(
        main,
        "get_llm",
        lambda: ("client", "settings", "cache")
    )

    checked = MagicMock()
    checked.model_dump.return_value = {"answer": "30 days"}

    ask = MagicMock(return_value=checked)
    monkeypatch.setattr(main.pipeline, "ask_document", ask)

    save = MagicMock()
    monkeypatch.setattr(main.db, "save_question", save)

    response = client.post(
        "/documents/123/ask",
        json={"question": "What is the notice period?"}
    )

    assert response.status_code == 200
    assert response.json() == {"answer": "30 days"}
    assert ask.called
    assert save.called


def test_ask_rejects_short_question(client):
    response = client.post(
        "/documents/123/ask",
        json={"question": "Hi"}
    )

    assert response.status_code == 422
