
"""Check every cited quote against the PDF page (Day 7)."""

from types import SimpleNamespace

from pydantic import BaseModel

from clauselens.qa.schema import Answer
from clauselens.extraction.verify import (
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

    checks = [
        verify_quote(citation.quote, citation.page, pages)
        for citation in answer.citations
    ]

    grounded = all(check == "verified" for check in checks)

    return CheckedAnswer(
        answer=answer,
        citation_checks=checks,
        grounded=grounded,
    )
