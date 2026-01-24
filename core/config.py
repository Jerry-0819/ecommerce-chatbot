import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    llm_provider: str = os.getenv("LLM_PROVIDER", "openai")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")

    rag_top_k: int = int(os.getenv("RAG_TOP_K", "3"))
    docs_path: str = os.getenv("DOCS_PATH", "data/docs")
    memory_path: str = os.getenv("MEMORY_PATH", "data/memory.json")

    db_url: str = os.getenv("DB_URL", "")
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))

    log_path: str = os.getenv("LOG_PATH", "logs/service.log")

settings = Settings()
