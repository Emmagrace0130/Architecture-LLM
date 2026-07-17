from app.rag.chunker import chunk_by_section

SAMPLE = """1006 Number of Exits
Some intro text about exits.

1006.2.1 Two Exits Required
Two exits shall be provided where the occupant load is 50 or more.
See Section 1005 and 1006.3 for details.

1006.3 Single Exit Spaces
A single exit is permitted for small spaces.
"""


def test_chunks_by_section():
    chunks = chunk_by_section(SAMPLE, document_id="doc1", code_family="IBC")
    sections = [c.section for c in chunks]
    assert sections == ["1006", "1006.2.1", "1006.3"]


def test_parent_section_and_references():
    chunks = chunk_by_section(SAMPLE, document_id="doc1")
    two_exits = next(c for c in chunks if c.section == "1006.2.1")
    assert two_exits.parent_section == "1006.2"
    assert "1005" in two_exits.references
    assert "1006.3" in two_exits.references


def test_no_headings_falls_back_to_single_chunk():
    chunks = chunk_by_section("Just some prose with no numbered headings.", document_id="doc1")
    assert len(chunks) == 1
    assert chunks[0].section is None


def test_empty_text_yields_no_chunks():
    assert chunk_by_section("   ", document_id="doc1") == []
