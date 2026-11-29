"""check_answer with a fake verifier (Day 7).

If your Day 5 verifier has another name, change VERIFIER below to match
the name imported in qa/verify.py.
"""

from clauselens.qa import verify as qa_verify
from clauselens.qa.schema import Answer, Citation

VERIFIER = "verify_quote"   # YOUR NAME (same as the import in qa/verify.py)

C1 = Citation(clause_id="c3", quote="rent line", page=1)
C2 = Citation(clause_id="c7", quote="deposit line", page=2)


def fake_verifier(monkeypatch, results: dict[str, str]):
    def fake(quote, *args, **kwargs):
        return results[quote]
    monkeypatch.setattr(qa_verify, VERIFIER, fake)


def test_all_verified_is_grounded(monkeypatch):
    fake_verifier(monkeypatch, {"rent line": "verified", "deposit line": "verified"})
    a = Answer(status="answered", answer="x", citations=[C1, C2], reason="r")
    checked = qa_verify.check_answer(a, pages=[])
    assert checked.citation_checks == ["verified", "verified"]
    assert checked.grounded is True


def test_one_wrong_page_is_not_grounded(monkeypatch):
    fake_verifier(monkeypatch, {"rent line": "verified", "deposit line": "wrong_page"})
    a = Answer(status="answered", answer="x", citations=[C1, C2], reason="r")
    checked = qa_verify.check_answer(a, pages=[])
    assert checked.citation_checks == ["verified", "wrong_page"]
    assert checked.grounded is False


def test_refused_has_no_checks(monkeypatch):
    fake_verifier(monkeypatch, {})
    a = Answer(status="refused", reason="not in lease")
    checked = qa_verify.check_answer(a, pages=[])
    assert checked.citation_checks == []
    assert checked.grounded is False
