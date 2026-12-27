from pathlib import Path
import pytest
from clauselens_v2.ingest.parser import clean_text, normalize, parse_pdf
from clauselens_v2.schemas.clause import Block_format

LEASE_01 = Path(__file__).parents[1] / "data" / "lease_01.pdf"


# clean_text

def test_clean_text_fixes_rupee_symbol():
    assert clean_text("rent of n25,000") == "rent of ₹25,000"

def test_clean_text_leaves_normal_words_alone():
    assert clean_text("Tenant") == "Tenant"


# normalize
@pytest.mark.parametrize(
    ("input_text", "expected"),
    [
        ("Hello   world", "Hello world"),
        ("Hello\tworld", "Hello world"),
        ("Hello\nworld", "Hello world"),
        ("  Hello world  ", "Hello world"),
        ("30 days’ notice", "30 days' notice"),
        ("‘tenant’", "'tenant'"),
        ("“rent”", '"rent"'),
        ("Normal text", "Normal text"),
        ("", ""),
    ],
)
def test_normalize(input_text, expected):
    assert normalize(input_text) == expected


# parse_pdf, on a real lease
@pytest.fixture(scope="module")
def blocks():
    return parse_pdf(str(LEASE_01))

def test_parse_pdf_returns_blocks(blocks):
    assert len(blocks) > 0
    assert all(isinstance(block, Block_format) for block in blocks)

def test_every_block_has_text_and_a_page(blocks):
    assert all(block.text.strip() for block in blocks)
    assert all(block.page >= 1 for block in blocks)

def test_rupee_amount_survives_parsing(blocks):
    assert any("₹25,000" in block.text for block in blocks)    