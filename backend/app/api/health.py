import logging
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks

from app.services.rag_service import rag_service

logger = logging.getLogger(__name__)
router = APIRouter()

ROLE_BOOK_MAPPING = {
    "AI/ML Engineer": [
        ("knowledge_base/ml_mitchell.pdf", "ml_mitchell"),
        ("knowledge_base/hundred_page_ml.pdf", "hundred_page_ml"),
        ("knowledge_base/ml_beginners.pdf", "ml_beginners"),
    ],
    "Backend Engineer": [
        ("knowledge_base/ml_mitchell.pdf", "ml_mitchell"),
    ],
    "Data Scientist": [
        ("knowledge_base/ml_with_python.pdf", "ml_with_python"),
        ("knowledge_base/ml_algorithms_brownlee.pdf", "ml_brownlee"),
    ],
    "Fullstack Engineer": [
        ("knowledge_base/ml_mitchell.pdf", "ml_mitchell"),
    ],
}


@router.get("/health")
async def health_check():
    collection_count = rag_service.collection.count()
    return {
        "status": "healthy",
        "knowledge_base_chunks": collection_count,
        "knowledge_base_ready": collection_count > 0,
    }


@router.post("/ingest-knowledge-base")
async def trigger_ingestion(background_tasks: BackgroundTasks):
    """Trigger knowledge base ingestion (run once after setup)."""
    background_tasks.add_task(_ingest_all_books)
    return {"message": "Knowledge base ingestion started in background"}


async def _ingest_all_books():
    """Ingest all available books into ChromaDB."""
    total = 0
    seen = set()

    for role, books in ROLE_BOOK_MAPPING.items():
        for file_path, source_name in books:
            if source_name in seen:
                continue
            path = Path(file_path)
            if not path.exists():
                logger.warning(f"Book not found: {file_path}")
                continue
            try:
                chunks = await rag_service.ingest_document(
                    file_path=str(path),
                    source_name=source_name,
                    role=role,
                )
                total += chunks
                seen.add(source_name)
                logger.info(f"Ingested {source_name}: {chunks} chunks")
            except Exception as e:
                logger.error(f"Failed to ingest {source_name}: {e}")

    logger.info(f"Knowledge base ingestion complete. Total chunks: {total}")
