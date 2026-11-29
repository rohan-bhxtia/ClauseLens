
"""Answer contract for free-form questions (Day 7)."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Citation(BaseModel):
    clause_id: str
    quote: str
    page: int


class Answer(BaseModel):
    status: Literal["answered", "refused"]
    answer: str | None = None
    citations: list[Citation] = Field(default_factory=list)
    reason: str

    @model_validator(mode="after")
    def check_rules(self) -> "Answer":
        if self.status == "answered":
            if self.answer is None or not self.answer.strip():
                raise ValueError(
                    "An answered response must contain a non-empty answer."
                )

            if not self.citations:
                raise ValueError(
                    "An answered response must contain at least one citation."
                )

        elif self.status == "refused":
            if self.answer is not None:
                raise ValueError(
                    "A refused response must have answer=None."
                )

            if self.citations:
                raise ValueError(
                    "A refused response must have no citations."
                )

        return self
