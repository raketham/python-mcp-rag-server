from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    server_name: str = "Knowledge RAG MCP"
    host: str = "0.0.0.0"
    port: int = 8000
    environment: str = "local"

    docs_dir: Path = Path("./data/documents")
    store_dir: Path = Path("./data/vector_store")

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size: int = 1000
    chunk_overlap: int = 150
    top_k: int = 5

    openai_api_key: str | None = None
    llm_model: str = "gpt-5.6"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    def model_post_init(self, __context) -> None:
        self.docs_dir = Path(self.docs_dir)
        self.store_dir = Path(self.store_dir)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.docs_dir.mkdir(parents=True, exist_ok=True)
    settings.store_dir.mkdir(parents=True, exist_ok=True)
    return settings
