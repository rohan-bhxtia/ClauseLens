
"""Manual check: ask one question about one lease.

Usage:
uv run python scripts/try_qa.py lease_01 "Can the landlord terminate early?"
"""

import sys
from pathlib import Path

from clauselens.config import get_settings
from clauselens.llm.cache import ResponseCache
from clauselens.llm.router import make_client
from clauselens.pipeline import ask_document


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(
            'Usage: try_qa.py <lease_id> "<your question>"'
        )

    doc_id = sys.argv[1]
    question = " ".join(sys.argv[2:])

    pdf_path = ROOT / "data" / f"{doc_id}.pdf"

    if not pdf_path.exists():
        sys.exit(f"PDF not found: {pdf_path}")

    # Prepare Gemini and cache.
    settings = get_settings()
    client = make_client(settings)
    cache = ResponseCache(settings.cache_dir)

    # Ask the question through our pipeline.
    result = ask_document(
        client,
        settings,
        cache,
        pdf_path,
        question,
    )

    print("\n----- QA RESULT -----")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()

