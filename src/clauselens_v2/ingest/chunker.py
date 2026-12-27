"""Step 2 of ingest: list of blocks -> list of clauses."""

import re
from clauselens_v2.schemas.clause import Block_format, Clause_format

# "2.1 Late fees" -> number "2.1", title "Late fees"
NUMBERED_HEADING = re.compile(r"^\s*(\d+(?:\.\d+)*)[.)]?\s*(.*)$")

def is_heading(block: Block_format) -> bool:
    return block.label.lower() in {"section_header", "title"}

def split_heading(text: str) -> tuple[str | None, str]:
    """Split a heading into its number (if it has one) and its title."""
    match = NUMBERED_HEADING.match(text)

    if not match:
        return None, text.strip()

    number, title = match.groups()
    return number, title.strip() or text.strip()


def build_clause(blocks: list[Block_format]) -> Clause_format:
    """Join one group of blocks into a single clause."""
    first = blocks[0]

    number = None
    title = ""
    if is_heading(first):
        number, title = split_heading(first.text)

    return Clause_format(
        number=number,
        title=title or "Preamble",  # text before the first heading
        text="\n\n".join(block.text for block in blocks),
        page=first.page,
    )


def groupBlocks_toClauses(blocks: list[Block_format]) -> list[Clause_format]:
    """Start a new group at every heading, then turn each group into a clause."""
    groups: list[list[Block_format]] = []

    for block in blocks:
        if is_heading(block) or not groups:
            groups.append([block])
        else:
            groups[-1].append(block)

    return [build_clause(group) for group in groups]