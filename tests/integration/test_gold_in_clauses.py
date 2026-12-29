"""Eval check: is every gold quote inside a clause, on the right page?"""

import json
from pathlib import Path

import pytest

from clauselens_v2.ingest.chunker import groupBlocks_toClauses
from clauselens_v2.ingest.parser import normalize, parse_pdf

ROOT = Path(__file__).parents[1]
GOLD_FILES = sorted((ROOT / "eval" / "gold").glob("lease_*.json"))


@pytest.mark.parametrize("gold_file", GOLD_FILES, ids=lambda path: path.stem)
def test_gold_quotes_are_in_clauses(gold_file):
    gold = json.loads(gold_file.read_text(encoding="utf-8"))
    pdf_path = ROOT / "data" / f"{gold['doc_id']}.pdf"
    clauses = groupBlocks_toClauses(parse_pdf(str(pdf_path)))

    found = {
        field: fact
        for field, fact in gold.items()
        if field != "doc_id" and fact["status"] == "found"
    }
    missing = [
        field
        for field, fact in found.items()
        if not any(
            normalize(fact["line"]) in normalize(clause.text)
            and clause.page == fact["page"]
            for clause in clauses
        )
    ]

    assert found, "no gold quotes were checked"
    assert missing == []