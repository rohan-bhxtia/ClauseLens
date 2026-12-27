"""The shape """

from typing import Generic, Literal, TypeVar
from pydantic import BaseModel, ConfigDict, model_validator
T = TypeVar("T")

class Duration(BaseModel):
    amount: int
    unit: Literal["days", "months", "years"]
class RentIncrease(BaseModel):
    percent: float
    when: Literal["every_year", "on_renewal", "conditional"]
class Maintenance(BaseModel):
    amount: int | None = None  # a lease can name the payer without an amount
    payer: Literal["tenant", "landlord", "shared"]


class Fact(BaseModel, Generic[T]):
    status: Literal["found", "not_stated", "unclear"]
    answer: T | None = None
    line: str | None = None  # exact quote from the lease
    page: int | None = None

    @model_validator(mode="after")
    def check_rules(self):
        has_answer = self.answer is not None
        has_line = self.line is not None
        has_page = self.page is not None

        if self.status == "found" and not (has_answer and has_line and has_page):
            raise ValueError("found needs an answer, line and page")

        if self.status == "not_stated" and (has_answer or has_line):
            raise ValueError("not_stated cannot have an answer or line")

        if self.status == "unclear" and (has_answer or not has_line or not has_page):
            raise ValueError("unclear needs a line and page, but no answer")

        return self


class LeaseFacts(BaseModel):
    model_config = ConfigDict(extra="forbid")  # reject misspelled field names

    doc_id: str

    agreement_type: Fact[Literal["rent", "leave_and_licence"]]
    monthly_rent: Fact[int]
    security_deposit: Fact[int]
    total_length: Fact[Duration]
    lock_in: Fact[Duration]
    lock_in_applies_to: Fact[Literal["tenant", "landlord", "both"]]
    tenant_notice: Fact[Duration]
    landlord_notice: Fact[Duration]
    tenant_can_leave_early: Fact[bool]
    landlord_can_end_early: Fact[bool]
    rent_increase: Fact[RentIncrease]
    maintenance: Fact[Maintenance]
    deposit_refund_time: Fact[Duration]
    auto_renewal: Fact[bool]
    late_fee: Fact[int]