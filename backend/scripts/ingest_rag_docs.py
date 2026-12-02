"""CLI script to chunk, embed, and index official documents into the RAG corpus."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory, dispose_engine
from app.voice_rag.schemas import RagDocumentCreateIn, SupportedRagLanguage
from app.voice_rag.service import VoiceRagAssistantService


def _read_docs(docs_dir: Path) -> list[tuple[str, str]]:
    if not docs_dir.exists():
        return []
    files = sorted(
        p for p in docs_dir.iterdir() if p.is_file() and p.suffix.lower() in (".md", ".txt")
    )
    items: list[tuple[str, str]] = []
    for file_path in files:
        text = file_path.read_text(encoding="utf-8").strip()
        if text:
            items.append((file_path.stem.replace("_", " ").title(), text))
    return items


async def ingest_directory(
    docs_dir: Path,
    source_org: str,
    doc_type: str,
    language: SupportedRagLanguage,
    *,
    db: AsyncSession | None = None,
) -> int:
    """Index all .md and .txt files in `docs_dir` idempotently."""
    docs = await asyncio.to_thread(_read_docs, docs_dir)
    if not docs:
        return 0
    svc = VoiceRagAssistantService()
    count = 0

    async def _process(session: AsyncSession) -> None:
        nonlocal count
        for title, text in docs:
            await svc.ingest_document(
                session,
                RagDocumentCreateIn(
                    title=title,
                    source_org=source_org,
                    doc_type=doc_type,
                    language=language,
                    content=text,
                ),
            )
            count += 1

    if db is not None:
        await _process(db)
    else:
        async with async_session_factory() as session:
            await _process(session)
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Index official docs into pgvector RAG.")
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--source-org", default="INCOIS")
    parser.add_argument("--doc-type", default="ADVISORY")
    parser.add_argument("--language", default="en")
    args = parser.parse_args()

    async def _run() -> None:
        n = await ingest_directory(
            args.dir, args.source_org, args.doc_type, args.language
        )
        print(f"Indexed {n} document(s).")
        await dispose_engine()

    asyncio.run(_run())


if __name__ == "__main__":
    main()
