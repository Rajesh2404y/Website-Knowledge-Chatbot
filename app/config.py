import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "local-rag-dev-secret")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "qwen3:8b")
    OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    CHROMA_DB_DIR = os.getenv("CHROMA_DB_DIR", str(BASE_DIR / "chroma_db"))
    SCRAPED_DATA_DIR = os.getenv("SCRAPED_DATA_DIR", str(BASE_DIR / "scraped_data"))
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads"))
    CHAT_HISTORY_PATH = os.getenv(
        "CHAT_HISTORY_PATH", str(BASE_DIR / "scraped_data" / "chat_history.json")
    )
    REQUEST_TIMEOUT_SECONDS = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))
    MAX_SCRAPE_CHARS = int(os.getenv("MAX_SCRAPE_CHARS", "250000"))
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))
    TOP_K = int(os.getenv("TOP_K", "3"))
    LLM_NUM_CTX = int(os.getenv("LLM_NUM_CTX", "2048"))
    LLM_NUM_PREDICT = int(os.getenv("LLM_NUM_PREDICT", "512"))

    @staticmethod
    def init_app(app):
        for path in (
            app.config["CHROMA_DB_DIR"],
            app.config["SCRAPED_DATA_DIR"],
            app.config["UPLOAD_DIR"],
        ):
            Path(path).mkdir(parents=True, exist_ok=True)
