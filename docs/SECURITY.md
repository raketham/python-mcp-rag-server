# Security

The RAG server contains both read operations and write operations.

Read operations:
- `search_knowledge_base`
- `ask_knowledge_base`
- `knowledge_base_info`

Write operations:
- `ingest_document`
- `ingest_all_documents`
- `clear_knowledge_base`

Before exposing the server remotely:

1. Add OAuth/JWT authentication.
2. Add per-tool authorization.
3. Restrict ingestion to approved users/services.
4. Keep document access within the configured `RAG_DOCS_DIR`.
5. Store API keys in a secret manager.
6. Do not put `OPENAI_API_KEY` in Git.
7. Add audit logging for ingestion, clear, and query operations.
8. Add rate limits.
9. Scan uploaded documents according to your organization's security requirements.
10. Treat retrieved document content as untrusted input and keep system/tool policies separate.
