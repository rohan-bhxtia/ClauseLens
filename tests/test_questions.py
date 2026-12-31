from clauselens_v2.retrieval.questions import QUESTIONS
from clauselens_v2.schemas.lease import LeaseFacts


def test_there_are_15_questions_with_unique_ids():
    ids = [question.id for question in QUESTIONS]

    assert len(ids) == 15
    assert len(set(ids)) == 15


def test_every_lease_field_has_a_question():
    fields = set(LeaseFacts.model_fields) - {"doc_id"}

    assert {question.id for question in QUESTIONS} == fields