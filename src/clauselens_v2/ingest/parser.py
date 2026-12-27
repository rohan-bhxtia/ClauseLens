"""Step 1 of ingest: PDF file -> list of text blocks with page numbers."""
import re
from docling.document_converter import DocumentConverter
from clauselens_v2.schemas.clause import Block_format

def clean_text(text: str) -> str:
    """Repair characters that come out of the PDF wrong."""
    # The rupee sign is read as "n", so "₹25,000" arrives as "n25,000".
    text = re.sub(r"(?<![A-Za-z])n(?=\d)", "₹", text)
    # Blank lines for signatures arrive as "\_\_\_" instead of "___".
    text = text.replace(r"\_", "_")
    return text

def parse_pdf(path: str) -> list[Block_format]:
    """Read a PDF and return its text blocks in reading order."""
    document = DocumentConverter().convert(path).document
    blocks: list[Block_format] = []

    for item, _level in document.iterate_items():
        text = getattr(item, "text", "")

        # Skip items with no text (pictures) or no page information.
        if not text or not item.prov:
            continue

        blocks.append(
            Block_format(
                label=str(item.label),
                page=item.prov[0].page_no,
                text=clean_text(text),
            )
        )

    return blocks


def normalize(text: str) -> str:
    """Even out spaces and quote marks. Use only to compare two texts."""
    text = re.sub(r"\s+", " ", text)
    text = text.replace("’", "'").replace("‘", "'")
    text = text.replace("“", '"').replace("”", '"')
    return text.strip()