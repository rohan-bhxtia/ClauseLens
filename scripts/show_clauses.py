"""Print the clauses of every lease, to check the chunker by eye."""

from pathlib import Path

from clauselens_v2.ingest.chunker import groupBlocks_toClauses
from clauselens_v2.ingest.parser import parse_pdf

for path in sorted(Path("data").glob("lease_*.pdf")):
    clauses = groupBlocks_toClauses(parse_pdf(str(path)))
    print(f"\n{path.name}: {len(clauses)} clauses")

    for clause in clauses:
        print(f"  page {clause.page} | {clause.number} | {clause.title[:50]}")