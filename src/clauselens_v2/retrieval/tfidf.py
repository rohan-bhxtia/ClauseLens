"""Search by matching words: rare words that match count more than common ones."""

from collections.abc import Mapping, Sequence
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
from clauselens_v2.schemas.clause import Clause_format

class TfidfRetriever:
    def __init__(
            self, 
            leases: Mapping[str, Sequence[Clause_format]]) -> None:
        texts: list[str] = []
        self._rows: dict[str, list[int]] = {}  # lease id -> its rows in the table

        for lease_id, clauses in leases.items():
            start = len(texts)
            texts.extend(f"{clause.title} {clause.text}" for clause in clauses)
            self._rows[lease_id] = list(range(start, len(texts)))

        # One table for all leases: a row per clause, a column per word.
        self._vectorizer = TfidfVectorizer(stop_words="english")
        self._matrix = self._vectorizer.fit_transform(texts)

    def search(self, lease_id: str, query: str, k: int) -> list[int]:
        """Positions of the k best clauses in this lease, best first."""
        if lease_id not in self._rows:
            raise ValueError(f"Unknown lease_id: {lease_id}")

        if k < 1:
            raise ValueError(f"k must be at least 1, got {k}")

        query_vector = self._vectorizer.transform([query])
        lease_matrix = self._matrix[self._rows[lease_id]]

        scores = linear_kernel(query_vector, lease_matrix).flatten()
        best_first = scores.argsort()[::-1]

        return [int(position) for position in best_first[:k]]