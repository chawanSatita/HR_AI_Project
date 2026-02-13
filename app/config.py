from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = "postgresql://hr_user:hr_password@localhost:5432/hr_screening"
    redis_url: str = "redis://localhost:6379/0"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    llm_api_key: str = "stub_api_key"
    llm_api_url: str = "http://localhost:11434"
    environment: str = "development"

    # Cache settings
    cache_ttl: int = 3600  # 1 hour

    # Vector settings
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_collection_name: str = "resumes"
    vector_dimension: int = 384

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
