# generates answer with the help of GEMINI
"""Answer a question from retrieved clauses, or refuse (Day 7)."""
# This file will contain the logic that asks Gemini to
# answer a question using the clauses retrieved by our existing RAG pipeline.

from pydantic import ValidationError

from clauselens.llm.router import call_with_fallback
from clauselens.qa.schema import Answer


SYSTEM = (
    "You answer questions about one Indian residential lease. "
    "Use ONLY the clauses given. Informational only, not legal advice."
)


def format_clauses(clauses) -> str:
    blocks = []

    for clause in clauses:
        blocks.append(
            f"[{clause.number or clause.title}] (page {clause.page})\n"
            f"{clause.text}"
        )

    return "\n\n".join(blocks)


def build_qa_prompt(question: str, clauses) -> str:
    return f"""
Answer the question using ONLY the clauses provided below.
Do not use outside knowledge or general legal knowledge.

For every answer:
- Cite the clause_id and page.
- Include ONE exact line copied from the clause as the quote.
- Do not paraphrase inside the quote.

If the clauses do not contain enough information:
- Set status to "refused".
- Set answer to null.
- Set citations to an empty list.
- Explain what information is missing in one sentence.

The reason must always be one sentence.

Question: {question}

Relevant clauses:
{format_clauses(clauses)}
"""


def refused(reason: str) -> Answer:
    return Answer(status="refused", reason=reason)


def answer_question(client, settings, cache, question: str, clauses) -> Answer:
    if not clauses:
        return refused("no relevant clauses found")

    prompt = build_qa_prompt(question, clauses)
    schema = Answer.model_json_schema()

    try:
        result = call_with_fallback(
            client, settings, prompt, cache, SYSTEM, schema
        )
        return Answer.model_validate_json(result.text)

    except ValidationError:
        return refused("model reply failed the answer rules")
