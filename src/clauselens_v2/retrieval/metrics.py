"""How we score search: did the right clause come back near the top?"""

from collections.abc import Sequence
from clauselens_v2.ingest.parser import normalize
from clauselens_v2.schemas.clause import Clause_format


def gold_clause_indexes(
    clauses: Sequence[Clause_format], 
    line: str, 
    page: int) -> set[int]:
    """Positions of the clauses that contain the gold line on the gold page."""
    needle = normalize(line)

    return {
        index
        for index, clause in enumerate(clauses)
        if needle in normalize(clause.text) and clause.page == page
    }


def hit_at_k(
        ranked: Sequence[int], 
        gold: set[int], 
        k: int) -> bool:
    """True if any right clause is in the first k search results."""
    if k < 1:
        raise ValueError(f"k must be at least 1, got {k}")

    for index in ranked[:k]:
        if index in gold:
            return True

    return False
######