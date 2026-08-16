from hashlib import sha256

from mcp_rag_server.models import Chunk


def chunk_text(text: str, source: str, chunk_size: int, overlap: int) -> list[Chunk]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size")

    normalized = " ".join(text.split())
    if not normalized:
        return []

    chunks: list[Chunk] = []
    start = 0
    index = 0

    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))

        if end < len(normalized):
            natural_break = normalized.rfind(" ", start, end)
            if natural_break > start + chunk_size // 2:
                end = natural_break

        chunk_text_value = normalized[start:end].strip()
        if chunk_text_value:
            chunk_id = sha256(
                f"{source}:{index}:{chunk_text_value}".encode("utf-8")
            ).hexdigest()
            chunks.append(
                Chunk(
                    id=chunk_id,
                    text=chunk_text_value,
                    source=source,
                    chunk_index=index,
                )
            )
            index += 1

        if end >= len(normalized):
            break

        start = max(0, end - overlap)

    return chunks
