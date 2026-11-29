"""answer_question with a fake router: no API calls (Day 7)."""

import json
from types import SimpleNamespace

from clauselens.qa import answer as qa_answer

VALID = {
    "status": "answered",
    "answer": "Rs 25,000 per month",
    "citations": [{"clause_id": "c3", "quote": "The monthly rent is Rs 25,000.", "page": 1}],
    "reason": "Clause 3 states the rent.",
}
MODEL_REFUSED = {"status": "refused", "answer": None, "citations": [],
                 "reason": "No clause mentions a swimming pool."}
BREAKS_RULES = {"status": "answered", "answer": "Rs 25,000", "citations": [], "reason": "x"}

CLAUSES = ["any non-empty list works: the prompt builder is faked below"]


def use_fake_router(monkeypatch, reply_text):
    calls = []

    def fake(*args, **kwargs):
        calls.append(1)
        return SimpleNamespace(text=reply_text)

    monkeypatch.setattr(qa_answer, "call_with_fallback", fake)
    monkeypatch.setattr(qa_answer, "build_qa_prompt", lambda q, c: "prompt")
    return calls


def test_valid_reply_gives_answer(monkeypatch):
    use_fake_router(monkeypatch, json.dumps(VALID))
    a = qa_answer.answer_question(None, None, None, "Rent?", CLAUSES)
    assert a.status == "answered"
    assert a.citations[0].page == 1


def test_model_refusal_is_kept(monkeypatch):
    use_fake_router(monkeypatch, json.dumps(MODEL_REFUSED))
    a = qa_answer.answer_question(None, None, None, "Pool?", CLAUSES)
    assert a.status == "refused"


def test_reply_breaking_rules_becomes_refusal(monkeypatch):
    use_fake_router(monkeypatch, json.dumps(BREAKS_RULES))
    a = qa_answer.answer_question(None, None, None, "Rent?", CLAUSES)
    assert a.status == "refused"
    assert a.answer is None


def test_not_json_becomes_refusal(monkeypatch):
    use_fake_router(monkeypatch, "sorry, I cannot help")
    a = qa_answer.answer_question(None, None, None, "Rent?", CLAUSES)
    assert a.status == "refused"


def test_no_clauses_refuses_without_calling_router(monkeypatch):
    calls = use_fake_router(monkeypatch, json.dumps(VALID))
    a = qa_answer.answer_question(None, None, None, "Rent?", [])
    assert a.status == "refused"
    assert calls == []
