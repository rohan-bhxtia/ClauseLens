"""A quote cited with the wrong page gets its real page from the PDF text.

A clause keeps only its starting page, so a quote from a later page used to be
cited with the wrong number. The page is now looked up in the PDF text.
"""

from pathlib import Path
from types import SimpleNamespace

from clauselens import pipeline
from clauselens.extraction.verify import find_quote_page
from clauselens.qa.schema import Answer, Citation
from clauselens.qa.verify import check_answer
from clauselens.retrieval.questions import Question
from clauselens.schemas.lease import Duration, Fact

PAGES = {
    1: "Rent agreement. The tenancy is for eleven months.",
    2: "Lock-in Period: Both parties agree to a lock-in period of six (6) months.",
}
QUOTE = "Both parties agree to a lock-in period of six (6) months."


def test_find_quote_page_returns_the_page_that_has_the_quote():
    assert find_quote_page(QUOTE, PAGES) == 2


def test_find_quote_page_returns_none_when_quote_is_missing():
    assert find_quote_page("This sentence is not in the lease.", PAGES) is None


def test_extraction_corrects_a_wrong_page(monkeypatch):
    # The model said page 1, but the quote is on page 2.
    fact = Fact[Duration](
        status="found",
        answer=Duration(amount=6, unit="months"),
        line=QUOTE,
        page=1,
    )
    monkeypatch.setattr(pipeline, "_load_document", lambda path: ([], [], PAGES))
    monkeypatch.setattr(pipeline, "_build_retriever", lambda clauses: None)
    monkeypatch.setattr(
        pipeline,
        "classify_document",
        lambda *a, **k: SimpleNamespace(doc_type="residential_lease", reason="test"),
    )
    monkeypatch.setattr(
        pipeline, "QUESTIONS", (Question(id="lock_in", text="Lock-in?", keywords=()),)
    )
    monkeypatch.setattr(pipeline, "extract_fact", lambda *a, **k: fact)

    result = pipeline.analyze_document(None, None, None, Path("lease.pdf"))

    assert result["facts"]["lock_in"]["page"] == 2
    assert result["quote_checks"]["lock_in"] == "verified"
    assert result["review"] == []


def test_a_quote_that_is_not_in_the_pdf_still_needs_review(monkeypatch):
    fact = Fact[Duration](
        status="found",
        answer=Duration(amount=6, unit="months"),
        line="A sentence the model made up.",
        page=1,
    )
    monkeypatch.setattr(pipeline, "_load_document", lambda path: ([], [], PAGES))
    monkeypatch.setattr(pipeline, "_build_retriever", lambda clauses: None)
    monkeypatch.setattr(
        pipeline,
        "classify_document",
        lambda *a, **k: SimpleNamespace(doc_type="residential_lease", reason="test"),
    )
    monkeypatch.setattr(
        pipeline, "QUESTIONS", (Question(id="lock_in", text="Lock-in?", keywords=()),)
    )
    monkeypatch.setattr(pipeline, "extract_fact", lambda *a, **k: fact)

    result = pipeline.analyze_document(None, None, None, Path("lease.pdf"))

    assert result["quote_checks"]["lock_in"] == "not_found"
    assert [item["field"] for item in result["review"]] == ["lock_in"]


def test_answer_citation_gets_its_real_page():
    answer = Answer(
        status="answered",
        answer="Six months.",
        citations=[Citation(clause_id="c1", quote=QUOTE, page=1)],
        reason="stated in the lock-in clause",
    )

    checked = check_answer(answer, PAGES)

    assert checked.answer.citations[0].page == 2
    assert checked.citation_checks == ["verified"]
    assert checked.grounded is True
