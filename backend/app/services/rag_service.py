import logging
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader

from app.core.config import settings

logger = logging.getLogger(__name__)

# Role-to-topics mapping for targeted retrieval
ROLE_TOPICS = {
    "AI/ML Engineer": [
        "machine learning algorithms", "neural networks", "deep learning",
        "model training", "overfitting regularization", "gradient descent",
        "classification regression", "feature engineering", "RAG embeddings",
        "transformer attention mechanism",
    ],
    "Backend Engineer": [
        "algorithms data structures", "system design scalability",
        "API design REST", "database optimization", "concurrency",
        "caching", "microservices", "distributed systems",
    ],
    "Data Scientist": [
        "statistical learning", "data preprocessing", "exploratory analysis",
        "model evaluation metrics", "hypothesis testing", "clustering",
        "dimensionality reduction", "feature selection",
    ],
    "Fullstack Engineer": [
        "web development", "frontend backend integration",
        "database design", "API development", "system architecture",
        "performance optimization",
    ],
}


class RAGService:
    def __init__(self):
        self.chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.embeddings = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            openai_api_key=settings.OPENAI_API_KEY,
        )
        self.collection = self.chroma_client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " "],
        )

    async def ingest_document(self, file_path: str, source_name: str, role: str) -> int:
        """Load, chunk, embed, and store a document in ChromaDB."""
        path = Path(file_path)

        if path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(path))
        else:
            loader = TextLoader(str(path))

        documents = loader.load()
        chunks = self.text_splitter.split_documents(documents)
        logger.info(f"Ingesting {len(chunks)} chunks from {source_name}")

        batch_size = 50
        total_added = 0

        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            texts = [c.page_content for c in batch]
            metadatas = [
                {
                    "source": source_name,
                    "role": role,
                    "page": c.metadata.get("page", 0),
                    "chunk_index": i + j,
                }
                for j, c in enumerate(batch)
            ]
            ids = [f"{source_name}_{i+j}" for j in range(len(batch))]

            embeddings = self.embeddings.embed_documents(texts)

            self.collection.add(
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids,
            )
            total_added += len(batch)

        logger.info(f"Successfully ingested {total_added} chunks from {source_name}")
        return total_added

    async def retrieve_context(
        self,
        query: str,
        role: str,
        n_results: int = None,
    ) -> list[dict]:
        """Retrieve relevant chunks for a query, filtered by role."""
        if n_results is None:
            n_results = settings.TOP_K_RETRIEVAL

        query_embedding = self.embeddings.embed_query(query)

        where_filter = {"role": {"$eq": role}} if role else None

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter,
            include=["documents", "metadatas", "distances"],
        )

        retrieved = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            retrieved.append(
                {
                    "text": doc,
                    "source": meta.get("source", "unknown"),
                    "relevance_score": 1 - dist,
                }
            )

        return retrieved

    def build_context_queries(
        self,
        extracted_skills: dict,
        role: str,
        previous_topics: list[str] | None = None,
    ) -> list[str]:
        """Build targeted retrieval queries from resume skills + role topics."""
        queries = []
        skills = extracted_skills.get("skills", [])
        domains = extracted_skills.get("domains", [])
        role_topics = ROLE_TOPICS.get(role, [])

        # Mix role-specific topics with candidate's skills
        for skill in skills[:3]:
            queries.append(f"{skill} concepts in {role}")

        for domain in domains[:2]:
            queries.append(f"{domain} techniques and applications")

        # Add role-specific topics not yet covered
        covered = set(previous_topics or [])
        for topic in role_topics:
            if topic not in covered:
                queries.append(topic)
                if len(queries) >= 6:
                    break

        return queries[:6]

    def is_collection_populated(self) -> bool:
        return self.collection.count() > 0


rag_service = RAGService()
