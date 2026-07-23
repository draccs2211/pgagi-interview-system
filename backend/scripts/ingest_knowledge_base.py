"""
Run this script ONCE after setup to ingest ML books into ChromaDB.

Usage:
    cd backend
    python scripts/ingest_knowledge_base.py

Make sure PDF books are placed in the knowledge_base/ directory first.
"""

import asyncio
import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.config import settings
from app.services.rag_service import rag_service
BASE = Path(__file__).parent.parent.parent / "knowledge_base"

BOOKS = [
    (BASE / "MachineLearningTomMitchell.pdf",                                                                    "ml_mitchell",  "AI/ML Engineer"),
    (BASE / "Machine Learning For Absolute Beginners.pdf",                                                       "ml_beginners", "AI/ML Engineer"),
    (BASE / "Artificial Intelligence, Machine Learning, and Deep Learning.pdf",                                  "ml_ai_dl",     "AI/ML Engineer"),
    (BASE / "Introduction to Machine Learning with Python ( PDFDrive.com )-min.pdf",                             "ml_python",    "Data Scientist"),
    (BASE / "Master Machine Learning Algorithms - Discover how they work and Implement Them From Scratch by Jason Brownlee (z-lib.org) (1).pdf", "ml_brownlee",  "Data Scientist"),
]


async def main():
    print("=" * 60)
    print("PGAGI Knowledge Base Ingestion")
    print("=" * 60)

    existing = rag_service.collection.count()
    if existing > 0:
        answer = input(f"\n⚠️  Collection already has {existing} chunks. Re-ingest? [y/N]: ")
        if answer.lower() != 'y':
            print("Skipped.")
            return

    total_chunks = 0
    for file_path, source_name, role in BOOKS:
        path = Path(file_path)
        if not path.exists():
            print(f"  ⚠️  Not found: {file_path} — skipping")
            continue

        print(f"\n📚 Ingesting: {source_name} ({role})")
        try:
            n = await rag_service.ingest_document(
                file_path=str(path),
                source_name=source_name,
                role=role,
            )
            total_chunks += n
            print(f"  ✅ {n} chunks added")
        except Exception as e:
            print(f"  ❌ Failed: {e}")

    print(f"\n{'=' * 60}")
    print(f"Ingestion complete. Total chunks in DB: {rag_service.collection.count()}")
    print(f"New chunks added this run: {total_chunks}")


if __name__ == "__main__":
    asyncio.run(main())
