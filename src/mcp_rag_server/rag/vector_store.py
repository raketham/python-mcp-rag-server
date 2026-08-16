import json
from pathlib import Path

import numpy as np

from mcp_rag_server.models import Chunk, SearchResult


class LocalVectorStore:
    """Small persistent vector store for learning/POC use.

    Metadata is stored as JSON and embeddings as a NumPy .npy matrix.
    Since embeddings are normalized, dot product equals cosine similarity.
    """

    def __init__(self, store_dir: Path):
        self.store_dir = store_dir
        self.store_dir.mkdir(parents=True, exist_ok=True)

        self.metadata_path = self.store_dir / "chunks.json"
        self.embeddings_path = self.store_dir / "embeddings.npy"

        self.chunks: list[Chunk] = []
        self.embeddings: np.ndarray | None = None
        self._load()

    def _load(self) -> None:
        if self.metadata_path.exists():
            payload = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            self.chunks = [Chunk.model_validate(item) for item in payload]

        if self.embeddings_path.exists():
            self.embeddings = np.load(self.embeddings_path)

        if self.embeddings is not None and len(self.chunks) != len(self.embeddings):
            raise RuntimeError("Vector store metadata and embedding counts do not match")

    def _persist(self) -> None:
        self.metadata_path.write_text(
            json.dumps([c.model_dump() for c in self.chunks], indent=2),
            encoding="utf-8",
        )
        if self.embeddings is not None:
            np.save(self.embeddings_path, self.embeddings)

    def remove_source(self, source: str) -> None:
        if not self.chunks:
            return

        keep = [i for i, chunk in enumerate(self.chunks) if chunk.source != source]
        self.chunks = [self.chunks[i] for i in keep]

        if self.embeddings is not None:
            if keep:
                self.embeddings = self.embeddings[keep]
            else:
                self.embeddings = None

        self._persist()

    def add(self, chunks: list[Chunk], embeddings: np.ndarray) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("chunks and embeddings must have the same length")

        if not chunks:
            return

        if self.embeddings is None:
            self.embeddings = embeddings
        else:
            if self.embeddings.shape[1] != embeddings.shape[1]:
                raise ValueError(
                    "Embedding dimension changed. Clear the store before changing models."
                )
            self.embeddings = np.vstack([self.embeddings, embeddings])

        self.chunks.extend(chunks)
        self._persist()

    def search(self, query_embedding: np.ndarray, top_k: int) -> list[SearchResult]:
        if not self.chunks or self.embeddings is None:
            return []

        scores = self.embeddings @ query_embedding
        top_k = max(1, min(top_k, len(self.chunks)))
        indexes = np.argsort(scores)[::-1][:top_k]

        return [
            SearchResult(
                source=self.chunks[i].source,
                chunk_index=self.chunks[i].chunk_index,
                score=float(scores[i]),
                text=self.chunks[i].text,
            )
            for i in indexes
        ]

    def clear(self) -> None:
        self.chunks = []
        self.embeddings = None
        if self.metadata_path.exists():
            self.metadata_path.unlink()
        if self.embeddings_path.exists():
            self.embeddings_path.unlink()

    def documents(self) -> list[str]:
        return sorted({c.source for c in self.chunks})

    @property
    def chunk_count(self) -> int:
        return len(self.chunks)
