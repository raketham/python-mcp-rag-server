from pathlib import Path

from mcp_rag_server.config import Settings
from mcp_rag_server.models import (
    IngestResponse,
    KnowledgeBaseInfo,
    RagAnswer,
    SearchResponse,
)
from mcp_rag_server.rag.chunker import chunk_text
from mcp_rag_server.rag.embedder import Embedder
from mcp_rag_server.rag.generator import AnswerGenerator
from mcp_rag_server.rag.loader import SUPPORTED_EXTENSIONS, load_document
from mcp_rag_server.rag.vector_store import LocalVectorStore


class RagService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.embedder = Embedder(settings.embedding_model)
        self.store = LocalVectorStore(settings.store_dir)
        self.generator = AnswerGenerator(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
        )

    def _safe_document_path(self, filename: str) -> Path:
        base = self.settings.docs_dir.resolve()
        candidate = (base / filename).resolve()

        if base != candidate and base not in candidate.parents:
            raise ValueError("filename must remain inside RAG_DOCS_DIR")

        if not candidate.exists() or not candidate.is_file():
            raise FileNotFoundError(f"Document not found: {candidate}")

        return candidate

    def ingest_document(self, filename: str) -> IngestResponse:
        path = self._safe_document_path(filename)
        text = load_document(path)

        source = path.relative_to(self.settings.docs_dir.resolve()).as_posix()

        chunks = chunk_text(
            text=text,
            source=source,
            chunk_size=self.settings.chunk_size,
            overlap=self.settings.chunk_overlap,
        )

        embeddings = self.embedder.embed_documents([c.text for c in chunks])

        # Re-indexing the same file replaces its old chunks.
        self.store.remove_source(source)
        self.store.add(chunks, embeddings)

        return IngestResponse(
            source=source,
            chunks_added=len(chunks),
            total_chunks=self.store.chunk_count,
        )

    def ingest_directory(self) -> list[IngestResponse]:
        responses: list[IngestResponse] = []
        for path in sorted(self.settings.docs_dir.rglob("*")):
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
                relative = path.relative_to(self.settings.docs_dir).as_posix()
                responses.append(self.ingest_document(relative))
        return responses

    def search(self, query: str, top_k: int | None = None) -> SearchResponse:
        if not query.strip():
            raise ValueError("query cannot be empty")

        vector = self.embedder.embed_query(query)
        results = self.store.search(vector, top_k or self.settings.top_k)
        return SearchResponse(query=query, results=results)

    def ask(self, question: str, top_k: int | None = None) -> RagAnswer:
        search_response = self.search(question, top_k)
        answer, generated = self.generator.answer(question, search_response.results)
        return RagAnswer(
            question=question,
            answer=answer,
            generated_with_llm=generated,
            sources=search_response.results,
        )

    def info(self) -> KnowledgeBaseInfo:
        return KnowledgeBaseInfo(
            documents=self.store.documents(),
            chunk_count=self.store.chunk_count,
            embedding_model=self.settings.embedding_model,
        )

    def clear(self) -> KnowledgeBaseInfo:
        self.store.clear()
        return self.info()
