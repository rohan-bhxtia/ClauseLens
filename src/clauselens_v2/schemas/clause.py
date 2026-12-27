"""The two shapes a lease passes through: small blocks, then full clauses."""

from pydantic import BaseModel

class Block_format(BaseModel):
    label: str  # what Docling thinks it is, like "section_header" or "text"
    text: str
    page: int


class Clause_format(BaseModel):
    number: str | None  # ex "3" or "2.1"; None if the heading has no number
    title: str
    text: str
    page: int  # page where the clause starts