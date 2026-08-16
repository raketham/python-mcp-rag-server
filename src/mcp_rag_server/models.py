from pydantic import BaseModel, Field


class Chunk(BaseModel):
    id: str
    text: str
    source: str
    chunk_index: int


class SearchResult(BaseModel):
    source: str
    chunk_index: int
    score: float
    text: str


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult] = Field(default_factory=list)


class IngestResponse(BaseModel):
    source: str
    chunks_added: int
    total_chunks: int


class RagAnswer(BaseModel):
    question: str
    answer: str
    generated_with_llm: bool
    sources: list[SearchResult] = Field(default_factory=list)


class KnowledgeBaseInfo(BaseModel):
    documents: list[str]
    chunk_count: int
    embedding_model: str
