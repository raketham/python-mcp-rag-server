# Python MCP RAG Server

**Recommended GitHub repository name: `python-mcp-rag-server`**

A complete learning/POC implementation of a **Model Context Protocol (MCP) server with Retrieval-Augmented Generation (RAG)**.

The project demonstrates the full RAG lifecycle:

```text
Documents
   -> load
   -> chunk
   -> embed
   -> persist vectors
   -> retrieve Top-K passages
   -> optionally generate a grounded answer
   -> expose everything as MCP tools
```

## Why this project

The previous MCP server demonstrated how to expose normal backend operations as MCP tools.
This project adds a knowledge layer so an AI client can ask questions about your own PDFs,
Word documents, Markdown files, and text files.

It deliberately uses a **simple local vector store** so the architecture is easy to understand.
You can later replace the vector store with pgvector, OpenSearch, Pinecone, Weaviate, Qdrant,
Chroma, or another production vector database without changing the overall MCP design.

---

## Tools and libraries used

### 1. MCP Python SDK / FastMCP

Used to expose the RAG functionality as MCP:

- tools
- resources
- prompts
- stdio transport
- Streamable HTTP transport

Production HTTP is configured with:

```python
FastMCP(
    ...,
    stateless_http=True,
    json_response=True,
)
```

The Streamable HTTP endpoint is normally:

```text
http://localhost:8000/mcp
```

### 2. Sentence Transformers

Used to turn document chunks and user queries into semantic embeddings.

Default model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The implementation uses:

- `encode_document()` for indexed document chunks
- `encode_query()` for user search questions
- normalized embeddings

### 3. NumPy

Used as the lightweight vector store/search engine.

Persistence:

```text
data/vector_store/chunks.json
data/vector_store/embeddings.npy
```

Because vectors are normalized, semantic similarity is calculated efficiently using dot product.

### 4. pypdf

Used for text extraction from `.pdf` documents.

### 5. python-docx

Used for `.docx` document text extraction.

### 6. OpenAI Python SDK — optional

If you configure `OPENAI_API_KEY`, `ask_knowledge_base` retrieves relevant chunks and sends
only that retrieved context to the configured model for grounded answer generation.

If no API key is configured, **the RAG search still works locally**. The MCP host can use the
retrieved passages as its own context.

### 7. Pydantic / pydantic-settings

Used for:

- configuration
- validation
- typed MCP responses

### 8. pytest

Unit testing.

### 9. Docker / Docker Compose

Container execution and local persistent volume mounting.

### 10. Kubernetes / EKS manifests

Starter deployment manifests are provided under `deploy/k8s`.

---

# Project structure

```text
python-mcp-rag-server/
│
├── src/
│   └── mcp_rag_server/
│       ├── __init__.py
│       ├── config.py
│       ├── models.py
│       ├── server.py
│       ├── stdio.py
│       ├── cli.py
│       │
│       └── rag/
│           ├── __init__.py
│           ├── loader.py
│           ├── chunker.py
│           ├── embedder.py
│           ├── vector_store.py
│           ├── generator.py
│           └── service.py
│
├── data/
│   ├── documents/
│   │   └── sample.md
│   └── vector_store/
│
├── tests/
│   ├── test_chunker.py
│   └── test_vector_store.py
│
├── deploy/
│   └── k8s/
│       ├── namespace.yaml
│       ├── pvc.yaml
│       ├── deployment.yaml
│       └── service.yaml
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── RAG_FLOW.md
│   ├── DEPLOYMENT.md
│   └── SECURITY.md
│
├── .github/workflows/ci.yml
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

---

# MCP tools exposed

## `ingest_document`

Indexes one file already placed inside `RAG_DOCS_DIR`.

Example:

```json
{
  "filename": "company-policy.pdf"
}
```

The filename is relative to your document directory. The implementation blocks path traversal
outside the configured document directory.

## `ingest_all_documents`

Indexes every supported document under the document directory.

Supported:

```text
.txt
.md
.pdf
.docx
```

## `search_knowledge_base`

Performs semantic retrieval only.

Example:

```json
{
  "query": "What is the deployment process?",
  "top_k": 5
}
```

Returns the matching source file, chunk number, similarity score, and source passage.

## `ask_knowledge_base`

Runs retrieval and optional grounded answer generation.

Example:

```json
{
  "question": "How do we deploy the service?",
  "top_k": 5
}
```

When `OPENAI_API_KEY` exists:

```text
question
   -> retrieve chunks
   -> build grounded prompt
   -> model
   -> answer + sources
```

Without `OPENAI_API_KEY`:

```text
question
   -> retrieve chunks
   -> return passages to MCP client
```

## `knowledge_base_info`

Returns:

- indexed filenames
- number of chunks
- embedding model

## `clear_knowledge_base`

Deletes local vector data.

It requires:

```json
{
  "confirm": true
}
```

Treat this as an administrative/write operation.

---

# Local setup

## Prerequisites

Install:

- Python 3.11+
- Git
- Node.js if you want MCP Inspector
- Docker if you want container testing

## 1. Create virtual environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

## 2. Install

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

The first Sentence Transformers run downloads the selected embedding model.

## 3. Configure

```bash
cp .env.example .env
```

Default configuration:

```text
RAG_DOCS_DIR=./data/documents
RAG_STORE_DIR=./data/vector_store
RAG_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
RAG_CHUNK_SIZE=1000
RAG_CHUNK_OVERLAP=150
RAG_TOP_K=5
```

---

# First RAG test

The project already contains:

```text
data/documents/sample.md
```

Index it:

```bash
rag-ingest sample.md
```

You should receive information about how many chunks were added.

You can also index every document:

```bash
rag-ingest
```

---

# Add your own documents

Copy files into:

```text
data/documents/
```

Example:

```text
data/documents/
├── architecture.pdf
├── deployment-guide.docx
├── kafka-runbook.md
└── application-notes.txt
```

Then:

```bash
rag-ingest
```

---

# Start the MCP server

## Streamable HTTP

```bash
python-mcp-rag-server
```

Endpoint:

```text
http://localhost:8000/mcp
```

## stdio

```bash
python-mcp-rag-server-stdio
```

---

# MCP Inspector

Run:

```bash
npx -y @modelcontextprotocol/inspector
```

Connect to:

```text
http://localhost:8000/mcp
```

You should see:

```text
ingest_document
ingest_all_documents
search_knowledge_base
ask_knowledge_base
knowledge_base_info
clear_knowledge_base
```

Test:

```text
knowledge_base_info
```

then:

```text
search_knowledge_base
query = "What embedding model is used?"
top_k = 3
```

---

# Enable full RAG answer generation

Retrieval works without an external LLM.

To additionally generate an answer, configure:

```bash
OPENAI_API_KEY=your-secret-key
RAG_LLM_MODEL=gpt-5.6
```

Do not commit `.env`.

Then restart the MCP server and call:

```text
ask_knowledge_base
```

The flow becomes:

```text
Question
  |
  v
Query Embedding
  |
  v
Vector Similarity Search
  |
  v
Top-K Document Chunks
  |
  v
Grounded Prompt
  |
  v
LLM
  |
  v
Answer + Retrieved Sources
```

---

# Chunking strategy

Defaults:

```text
chunk size: 1000 characters
overlap:    150 characters
```

The overlap reduces the chance that an important sentence boundary is lost between chunks.

Tune these based on your content:

Small FAQs/code notes:

```text
500–800
```

Normal documentation:

```text
800–1500
```

Long narrative documents may benefit from larger semantic chunks or a more advanced splitter.

---

# Retrieval scoring

The embedding model creates normalized vectors.

The store computes:

```text
document_embedding dot query_embedding
```

For normalized vectors this is equivalent to cosine similarity.

Higher scores mean the vectors are more semantically similar.

Do not treat a score as a universal probability. Thresholds should be evaluated using your own
documents and queries.

---

# Persistent storage

After ingestion:

```text
data/vector_store/
├── chunks.json
└── embeddings.npy
```

Restarting the server reloads this data automatically.

Re-ingesting the same source filename replaces its old chunks.

---

# Tests

```bash
pytest -q
```

Lint:

```bash
ruff check .
```

---

# Docker

```bash
docker compose up --build
```

Volumes:

```text
./data/documents     -> /app/data/documents
./data/vector_store  -> /app/data/vector_store
```

This means vector data survives container recreation.

---

# Production/EKS

The included NumPy store is best for:

- learning
- development
- single-instance POC
- small document collections

For a production service with multiple replicas, replace it with a shared vector database.

The production flow should look like:

```text
AI Client
   |
 HTTPS + OAuth/JWT
   |
API Gateway / ALB / Ingress
   |
MCP RAG Server
   |
   +--> Shared Vector DB
   +--> Document Store (S3 etc.)
   +--> Embedding Service/Model
   +--> Optional LLM
```

Starter EKS files are under:

```text
deploy/k8s/
```

See:

```text
docs/DEPLOYMENT.md
```

---

# Security

Before remote exposure, implement:

- OAuth/JWT
- server-side per-tool authorization
- TLS
- audit logs
- rate limiting
- approved document upload/ingestion
- secret manager integration
- input validation
- network restrictions

`ingest_*` and `clear_knowledge_base` are write operations. Do not give all users permission to
invoke them in production.

See:

```text
docs/SECURITY.md
```

---

# Recommended learning sequence

### Phase 1
Run sample document ingestion locally.

### Phase 2
Test semantic search through MCP Inspector.

### Phase 3
Add your own PDFs and Word documents.

### Phase 4
Enable optional answer generation.

### Phase 5
Replace the NumPy vector store with a production vector database.

### Phase 6
Add authentication/authorization and deploy using Streamable HTTP.

---

# Recommended repository name

```text
python-mcp-rag-server
```

Recommended description:

```text
Python MCP server with document ingestion, semantic retrieval, persistent vector search, and RAG-based question answering.
```
