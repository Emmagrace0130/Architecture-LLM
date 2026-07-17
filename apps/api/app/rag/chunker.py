import re

from app.schemas.code_chunk import CodeChunk

# Matches a code section heading at the start of a line, e.g.:
#   "1006.2.1 Egress based on occupant load"
#   "1006 Number of Exits and Exit Access Doorways"
# Captures the dotted section number and the rest of the line as the title.
_SECTION_HEADING = re.compile(
    r"^\s*(?P<section>\d+(?:\.\d+)*)\s+(?P<title>[A-Z][^\n]*)$",
    re.MULTILINE,
)

# Cross-references to other sections mentioned inside body text. Matches either
# an explicit "Section NNNN" (any number, including top-level) or a bare dotted
# number like "1006.3". Bare numbers without a dot are ignored unless prefixed
# with "Section", to avoid catching occupant-load counts like "50" or "75".
_REFERENCE = re.compile(r"Section\s+(\d+(?:\.\d+)*)|\b(\d+(?:\.\d+)+)\b")


def _parent_section(section: str) -> str | None:
    if "." not in section:
        return None
    return section.rsplit(".", 1)[0]


def chunk_by_section(
    text: str,
    *,
    document_id: str,
    jurisdiction: str | None = None,
    authority: str | None = None,
    code_family: str | None = None,
    code_edition: str | None = None,
    effective_date: str | None = None,
    source_url: str | None = None,
) -> list[CodeChunk]:
    """Split code text into one chunk per numbered section heading.

    Falls back to a single chunk if no headings are found, so arbitrary
    documents still ingest (just without section granularity).
    """
    matches = list(_SECTION_HEADING.finditer(text))

    common = dict(
        document_id=document_id,
        jurisdiction=jurisdiction,
        authority=authority,
        code_family=code_family,
        code_edition=code_edition,
        effective_date=effective_date,
        source_url=source_url,
    )

    if not matches:
        body = text.strip()
        if not body:
            return []
        return [CodeChunk(content=body, **common)]

    chunks: list[CodeChunk] = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        section = m.group("section")
        title = m.group("title").strip()
        content = text[start:end].strip()

        # findall returns tuples (one group per alternative); take whichever matched.
        references = sorted(
            {
                ref
                for groups in _REFERENCE.findall(content)
                for ref in groups
                if ref and ref != section
            }
        )

        chunks.append(
            CodeChunk(
                section=section,
                title=title,
                content=content,
                parent_section=_parent_section(section),
                references=references,
                **common,
            )
        )
    return chunks
