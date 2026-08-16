from pathlib import Path

import numpy as np

from mcp_rag_server.models import Chunk
from mcp_rag_server.rag.vector_store import LocalVectorStore


def test_vector_store_search(tmp_path: Path):
    store = LocalVectorStore(tmp_path)
    chunks = [
        Chunk(id="1", text="alpha", source="a.txt", chunk_index=0),
        Chunk(id="2", text="beta", source="b.txt", chunk_index=0),
    ]
    vectors = np.asarray([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32)
    store.add(chunks, vectors)

    results = store.search(np.asarray([1.0, 0.0], dtype=np.float32), 1)
    assert results[0].source == "a.txt"
