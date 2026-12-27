import json
from pathlib import Path
import pytest
from pydantic import ValidationError
from clauselens_v2.schemas.lease import Fact, LeaseFacts

GOLD_DIR = Path(__file__).parents[1] / "eval" / "gold"
GOLD_FILES = sorted(GOLD_DIR.glob("*.json"))


def test_valid_found_fact_is_accepted():
    fact = Fact[int](status="found", answer=30000, line="Rent is Rs. 30000", page=2)
    assert fact.answer == 30000


@pytest.mark.parametrize(
    "bad_fact",
    [
        {"status": "found", "line": "Rent is Rs. 25,000", "page": 2},
        {"status": "not_stated", "answer": 25000},
        {"status": "unclear", "answer": 25000, "line": "Terms conflict.", "page": 2},
    ],
    ids=["found_without_answer", "not_stated_with_answer", "unclear_with_answer"],
)
def test_contradictory_fact_is_rejected(bad_fact):
    with pytest.raises(ValidationError):
        Fact[int](**bad_fact)

def test_there_are_five_gold_files():
    assert len(GOLD_FILES) == 5


@pytest.mark.parametrize("path", GOLD_FILES, ids=lambda path: path.stem)
def test_gold_file_matches_schema(path):
    LeaseFacts.model_validate_json(path.read_text(encoding="utf-8"))


def test_misspelled_field_is_rejected():
    data = json.loads(GOLD_FILES[0].read_text(encoding="utf-8"))
    data["tennant_notice"] = {"status": "not_stated"}

    with pytest.raises(ValidationError):
        LeaseFacts.model_validate(data)