#!/usr/bin/env python3
"""Ingest a code document (txt or pdf) into the vector store.

Usage:
    python scripts/ingest_codes.py path/to/doc.txt \
        --document-id ibc-2021-ch10 --code-family IBC --code-edition 2021 \
        --jurisdiction Tennessee

Run from the repo root with the api venv active:
    apps/api/.venv/bin/python scripts/ingest_codes.py ...
"""
import argparse
import asyncio
import sys
from pathlib import Path

# Make the api app importable when run from the repo root.
API_ROOT = Path(__file__).resolve().parents[1] / "apps" / "api"
sys.path.insert(0, str(API_ROOT))

from app.core.config import get_settings  # noqa: E402
from app.rag.chunker import chunk_by_section  # noqa: E402
from app.rag.ingest import ingest_chunks  # noqa: E402


def read_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8")


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--document-id", required=True)
    parser.add_argument("--jurisdiction")
    parser.add_argument("--authority")
    parser.add_argument("--code-family")
    parser.add_argument("--code-edition")
    parser.add_argument("--effective-date")
    parser.add_argument("--source-url")
    args = parser.parse_args()

    text = read_document(args.path)
    chunks = chunk_by_section(
        text,
        document_id=args.document_id,
        jurisdiction=args.jurisdiction,
        authority=args.authority,
        code_family=args.code_family,
        code_edition=args.code_edition,
        effective_date=args.effective_date,
        source_url=args.source_url,
    )
    print(f"Parsed {len(chunks)} chunks from {args.path.name}")

    settings = get_settings()
    ingested = await ingest_chunks(chunks, settings)
    print(f"Ingested {ingested} chunks into collection '{settings.qdrant_collection}'")


if __name__ == "__main__":
    asyncio.run(main())
