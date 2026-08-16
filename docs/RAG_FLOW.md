# RAG Request Flow

## Ingestion

1. Place a supported file inside `data/documents`.
2. Call `rag-ingest <filename>` or the `ingest_document` MCP tool.
3. Loader extracts text.
4. Chunker splits text with configured overlap.
5. Sentence Transformers creates document embeddings.
6. Embeddings and chunk metadata are persisted under `data/vector_store`.

## Search

1. User supplies a semantic query.
2. Sentence Transformers creates a query embedding.
3. The vector store calculates dot-product similarity against normalized document embeddings.
4. Top-K passages are returned with filenames and scores.

## Answer Generation

1. `ask_knowledge_base` performs retrieval first.
2. If `OPENAI_API_KEY` is configured, retrieved passages are sent as grounded context to the configured model.
3. The generated answer and retrieved passages are both returned.
4. If no API key is configured, retrieval still works and the MCP host can use returned passages directly.
