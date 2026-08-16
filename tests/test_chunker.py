from mcp_rag_server.rag.chunker import chunk_text


def test_chunker_generates_chunks():
    chunks = chunk_text(
        "This is a test document. " * 50,
        source="test.txt",
        chunk_size=100,
        overlap=20,
    )
    assert len(chunks) > 1
    assert chunks[0].source == "test.txt"
