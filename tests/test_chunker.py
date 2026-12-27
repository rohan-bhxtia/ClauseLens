from clauselens_v2.ingest.chunker import groupBlocks_toClauses
from clauselens_v2.schemas.clause import Block_format

def heading(text, page=1):
    return Block_format(label="section_header", text=text, page=page)

def paragraph(text, page=1):
    return Block_format(label="text", text=text, page=page)

def test_numbered_headings_start_new_clauses():
    clauses = groupBlocks_toClauses([
        heading("1. PREMISES"),
        paragraph("The property is in Delhi."),
        heading("2. RENT"),
        paragraph("Monthly rent is 25000."),
    ])

    assert [(c.number, c.title) for c in clauses] == [("1", "PREMISES"), ("2", "RENT")]
    assert "The property is in Delhi." in clauses[0].text


def test_heading_without_a_number():
    clauses = groupBlocks_toClauses([heading("PARTIES AND DATE"), paragraph("A and B.")])

    assert len(clauses) == 1
    assert clauses[0].number is None
    assert clauses[0].title == "PARTIES AND DATE"


def test_text_before_first_heading_is_the_preamble():
    clauses = groupBlocks_toClauses([paragraph("Test document."), heading("1. RENT")])

    assert [c.title for c in clauses] == ["Preamble", "RENT"]


def test_clause_across_two_pages_keeps_its_starting_page():
    clauses = groupBlocks_toClauses([
        heading("1. PREMISES", page=1),
        paragraph("The property has two bedrooms.", page=2),
        heading("2. RENT", page=2),
    ])

    assert "The property has two bedrooms." in clauses[0].text
    assert [c.page for c in clauses] == [1, 2]