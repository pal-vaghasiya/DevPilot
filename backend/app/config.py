from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "postgresql://devpilot:devpilot123@localhost:5432/devpilot"

    # OpenAI
    openai_api_key: str = ""

    # Embedding model
    embedding_model: str = "text-embedding-3-small"
    embedding_dimension: int = 1536

    # LLM model
    llm_model: str = "gpt-4o-mini"

    # FAISS
    faiss_index_path: str = os.path.join(os.getcwd(), "faiss_index")

    # Clone directory
    clone_dir: str = os.path.join(os.getcwd(), "cloned_repos")

    # RAG settings
    chunk_size: int = 200  # lines per chunk
    chunk_overlap: int = 20  # overlap lines
    top_k: int = 8  # number of chunks to retrieve

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()
