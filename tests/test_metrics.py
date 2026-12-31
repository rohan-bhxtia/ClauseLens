import pytest

from clauselens_v2.retrieval.metrics import gold_clause_indexes, hit_at_k
from clauselens_v2.schemas.clause import Clause_format


def clause(text, page=1):
    return Clause_format(number=None, title="Any title", text=text, page=page)


# gold_clause_indexes: which clause is the right one?

def test_finds_the_clause_with_the_gold_line():
    clauses = [clause("Rent is 20000."), clause("Deposit is 50000."), clause("Notice.")]
    assert gold_clause_indexes(clauses, "Deposit is 50000.", page=1) == {1}


def test_same_line_on_another_page_does_not_count():
    clauses = [clause("Rent is 20000.", page=1)]

    assert gold_clause_indexes(clauses, "Rent is 20000.", page=2) == set()


def test_can_find_more_than_one_clause():
    clauses = [clause("Deposit is 50000."), clause("Rent."), clause("Deposit is 50000.")]

    assert gold_clause_indexes(clauses, "Deposit is 50000.", page=1) == {0, 2}


# hit_at_k: did search put it near the top?

@pytest.mark.parametrize(
    ("k", "expected"),
    [(1, False), (2, False), (3, True), (5, True), (10, True)],
)
def test_hit_depends_on_how_far_down_we_look(k, expected):
    # Clause 7 is the right one, and search ranked it third.
    assert hit_at_k(ranked=[4, 2, 7, 1, 5], gold={7}, k=k) is expected


def test_k_below_one_is_rejected():
    with pytest.raises(ValueError):
        hit_at_k(ranked=[4, 2], gold={2}, k=0)