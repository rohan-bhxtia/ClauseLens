
"""Check every cited quote against the PDF page (Day 7)."""

from types import SimpleNamespace

from pydantic import BaseModel

from clauselens.qa.schema import Answer
from clauselens.extraction.verify import (
    find_quote_page,
    verify_quote as day5_verify_quote,
)


class CheckedAnswer(BaseModel):
    answer: Answer
    citation_checks: list[str]
    grounded: bool


def verify_quote(quote: str, page: int, pages) -> str:
    """Adapt a Day 7 citation to the Day 5 verifier interface."""
    fact_like = SimpleNamespace(line=quote, page=page)
    return day5_verify_quote(fact_like, pages)


def check_answer(answer: Answer, pages) -> CheckedAnswer:
    """Verify every citation and determine whether the answer is grounded."""

    if answer.status == "refused":
        return CheckedAnswer(
            answer=answer,
            citation_checks=[],
            grounded=False,
        )

    checks = []

    for citation in answer.citations:
        check = verify_quote(citation.quote, citation.page, pages)

        # Same fix as extraction: take the real page from the PDF text.
        if check == "wrong_page":
            real_page = find_quote_page(citation.quote, pages)
            if real_page is not None:
                citation.page = real_page
                check = verify_quote(citation.quote, citation.page, pages)

        checks.append(check)

    grounded = all(check == "verified" for check in checks)

    return CheckedAnswer(
        answer=answer,
        citation_checks=checks,
        grounded=grounded,
    )
