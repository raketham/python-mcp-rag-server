from mcp.server.fastmcp import FastMCP

from mcp_rag_server.config import get_settings
from mcp_rag_server.rag import RagService


settings = get_settings()

mcp = FastMCP(
    name=settings.server_name,
    instructions="""
    RAG-enabled MCP server.

    Use search_knowledge_base when the user needs matching source passages.
    Use ask_knowledge_base when the user asks a question about indexed documents.
    Use knowledge_base_info to inspect indexed document state.

    Ingestion and clearing mutate the local knowledge base. Only use them when explicitly requested.
    """,
    stateless_http=True,
    json_response=True,
)

rag = RagService(settings)


@mcp.tool()
def ingest_document(filename: str) -> dict:
    """Index one .txt, .md, .pdf, or .docx file located inside RAG_DOCS_DIR."""
    return rag.ingest_document(filename).model_dump()


@mcp.tool()
def ingest_all_documents() -> list[dict]:
    """Index all supported documents under RAG_DOCS_DIR."""
    return [r.model_dump() for r in rag.ingest_directory()]


@mcp.tool()
def search_knowledge_base(query: str, top_k: int = 5) -> dict:
    """Semantic search over indexed document chunks. Returns passages and similarity scores."""
    return rag.search(query=query, top_k=top_k).model_dump()


@mcp.tool()
def ask_knowledge_base(question: str, top_k: int = 5) -> dict:
    """Answer a question from retrieved knowledge-base context.

    If OPENAI_API_KEY is set, this generates a grounded answer.
    Otherwise it returns retrieved sources with a retrieval-only message.
    """
    return rag.ask(question=question, top_k=top_k).model_dump()


@mcp.tool()
def knowledge_base_info() -> dict:
    """List indexed documents, chunk count, and embedding model."""
    return rag.info().model_dump()


@mcp.tool()
def clear_knowledge_base(confirm: bool = False) -> dict:
    """Delete all locally indexed chunks and embeddings. Requires confirm=true."""
    if not confirm:
        raise ValueError("Set confirm=true to clear the knowledge base")
    return rag.clear().model_dump()


@mcp.resource("rag://architecture")
def rag_architecture() -> str:
    return """
    Documents -> loader -> chunker -> SentenceTransformer embeddings
    -> persistent NumPy vector store -> semantic retrieval
    -> optional OpenAI grounded answer generation.
    """


@mcp.prompt()
def grounded_qa(question: str) -> str:
    return (
        "Answer the following question using the ask_knowledge_base MCP tool. "
        "Do not claim facts that are not supported by retrieved passages. "
        f"Question: {question}"
    )


def main() -> None:
    mcp.run(
        transport="streamable-http",
        host=settings.host,
        port=settings.port,
    )


if __name__ == "__main__":
    main()
