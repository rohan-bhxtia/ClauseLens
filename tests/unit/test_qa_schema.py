"""Answer contract rules (Day 7)."""

import pytest
from pydantic import ValidationError

from clauselens.qa.schema import Answer, Citation

CIT = Citation(clause_id="c3", quote="The monthly rent is Rs 25,000.", page=1)


def test_answered_with_citation_is_valid():
    a = Answer(status="answered", answer="Rs 25,000", citations=[CIT],
               reason="Clause 3 states the rent.")
    assert a.status == "answered"


def test_refused_with_nothing_is_valid():
    a = Answer(status="refused", reason="The lease does not mention a pool.")
    assert a.answer is None and a.citations == []


def test_answered_without_citation_fails():
    with pytest.raises(ValidationError):
        Answer(status="answered", answer="Rs 25,000", reason="x")


def test_answered_with_blank_answer_fails():
    with pytest.raises(ValidationError):
        Answer(status="answered", answer="   ", citations=[CIT], reason="x")


def test_answered_with_no_answer_fails():
    with pytest.raises(ValidationError):
        Answer(status="answered", citations=[CIT], reason="x")


def test_refused_with_answer_fails():
    with pytest.raises(ValidationError):
        Answer(status="refused", answer="Rs 25,000", reason="x")


def test_refused_with_citation_fails():
    with pytest.raises(ValidationError):
        Answer(status="refused", citations=[CIT], reason="x")
