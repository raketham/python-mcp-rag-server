# RAG Architecture

```text
Documents (.txt/.md/.pdf/.docx)
        |
        v
Document Loader
        |
        v
Text Chunker
        |
        v
Sentence Transformers
        |
        v
Normalized Embeddings
        |
        v
Persistent NumPy Vector Store
        |
        +--------------------+
        |                    |
        v                    v
Semantic Search      Optional LLM Generation
        |                    |
        +---------+----------+
                  |
                  v
             MCP Tools
                  |
                  v
        MCP Host / AI Client
```

The local vector store is intentionally simple for learning and POC use. For large or distributed
production workloads, replace it with a managed/shared vector database while retaining the same
RagService interface.
