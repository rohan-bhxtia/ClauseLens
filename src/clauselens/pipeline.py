
"""Connect Days 2-7 into complete document workflows."""

import hashlib
from pathlib import Path

from clauselens.classify.classifier import classify_document
from clauselens.extraction.extract import extract_fact, ExtractionError
from clauselens.extraction.verify import (
    build_page_text,
    find_quote_page,
    verify_quote,
)
from clauselens.ingest.parser import parse_pdf
from clauselens.ingest.chunker import groupBlocks_toClauses
from clauselens.qa.answer import answer_question
from clauselens.qa.verify import CheckedAnswer, check_answer
from clauselens.retrieval.tfidf import TfidfRetriever
from clauselens.retrieval.questions import QUESTIONS
from clauselens.risk.rules import check_risks
from clauselens.risk.review import needs_review


def _load_document(pdf_path: Path):
    """Parse a PDF into blocks, clauses and page text."""
    blocks = parse_pdf(str(pdf_path))
    clauses = groupBlocks_toClauses(blocks)
    page_text = build_page_text(blocks)

    return blocks, clauses, page_text


def _build_retriever(clauses):
    """Build a TF-IDF retriever for this document."""
    if not clauses:
        return None

    return TfidfRetriever({"document": clauses})


def _get_top_clauses(retriever, clauses, query: str):
    """Retrieve the three most relevant clauses."""
    if retriever is None:
        return []

    positions = retriever.search(
        lease_id="document",
        query=query,
        k=3,
    )

    return [clauses[position] for position in positions]


def analyze_document(
    client,
    settings,
    cache,
    pdf_path: Path,
) -> dict:
    """Classify, extract, verify and assess a lease."""

    # 1. Parse the PDF and group blocks into clauses.
    blocks, clauses, page_text = _load_document(pdf_path)

    # 2. Get text from the first page for classification.
    first_page_text = page_text.get(1, "")

    classification = classify_document(
        client,
        settings,
        cache,
        first_page_text,
    )

    # 3. Stop if the document is not a residential lease.
    if classification.doc_type != "residential_lease":
        return {
            "doc_type": classification.doc_type,
            "reason": classification.reason,
            "facts": {},
            "quote_checks": {},
            "errors": {},
            "flags": [],
            "review": [],
        }

    # 4. Build the retriever.
    retriever = _build_retriever(clauses)

    facts = {}
    quote_checks = {}
    errors = {}

    # 5. Extract all 15 predefined lease facts.
    for question in QUESTIONS:
        field = question.id

        try:
            top_clauses = _get_top_clauses(
                retriever,
                clauses,
                question.text,
            )

            fact = extract_fact(
                client,
                settings,
                cache,
                field,
                question.text,
                top_clauses,
            )

            facts[field] = fact

            # 6. Verify the extracted quote against its page.
            check = verify_quote(fact, page_text)

            # A quote that exists on a different page only has the wrong page
            # number. Take the real page from the PDF text, then check again.
            if check == "wrong_page":
                real_page = find_quote_page(fact.line, page_text)
                if real_page is not None:
                    fact.page = real_page
                    check = verify_quote(fact, page_text)

            quote_checks[field] = check

        except ExtractionError as error:
            errors[field] = str(error)

    # 7. Run deterministic risk rules.
    flags = check_risks(facts)

    # 8. Identify facts that need human review.
    review = needs_review(
        facts,
        quote_checks,
        errors,
    )

    # 9. Return JSON-safe results.
    return {
        "doc_type": classification.doc_type,
        "reason": classification.reason,
        "facts": {
            field: fact.model_dump(mode="json")
            for field, fact in facts.items()
        },
        "quote_checks": quote_checks,
        "errors": errors,
        "flags": [
            flag.model_dump(mode="json")
            for flag in flags
        ],
        "review": [
            item.model_dump(mode="json")
            for item in review
        ],
    }


def ask_document(
    client,
    settings,
    cache,
    pdf_path: Path,
    question: str,
) -> CheckedAnswer:
    """Answer a user's question using retrieved lease clauses."""

    # 1. Parse the PDF and group blocks into clauses.
    blocks, clauses, page_text = _load_document(pdf_path)

    # 2. Build the retriever.
    retriever = _build_retriever(clauses)

    # 3. Retrieve the three most relevant clauses.
    top_clauses = _get_top_clauses(
        retriever,
        clauses,
        question,
    )

    # 4. Generate an answer or refusal.
    answer = answer_question(
        client,
        settings,
        cache,
        question,
        top_clauses,
    )

    # 5. Verify the citations.
    return check_answer(
        answer,
        page_text,
    )
