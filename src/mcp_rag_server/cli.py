import argparse

from mcp_rag_server.config import get_settings
from mcp_rag_server.rag import RagService


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest documents into the MCP RAG knowledge base")
    parser.add_argument(
        "filename",
        nargs="?",
        help="File relative to RAG_DOCS_DIR. Omit to ingest all supported documents.",
    )
    args = parser.parse_args()

    service = RagService(get_settings())

    if args.filename:
        print(service.ingest_document(args.filename).model_dump_json(indent=2))
    else:
        for result in service.ingest_directory():
            print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
