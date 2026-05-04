from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    claude_api_key: str

    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection: str = "knowledge_base"

    postgres_dsn: str = "postgresql+asyncpg://user:password@localhost:5432/ragdb"

    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_version: str = "v1"
    llm_model: str = "claude-opus-4-7"

    chunk_size: int = 400
    chunk_overlap: int = 75

    redis_url: str = "redis://localhost:6379"
    semantic_cache_threshold: float = 0.92
    semantic_cache_ttl: int = 3600


settings = Settings()
