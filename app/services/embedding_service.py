from flask import current_app
from langchain_ollama import OllamaEmbeddings


class EmbeddingService:
    _client_cache: OllamaEmbeddings | None = None

    def __init__(self):
        pass

    @property
    def client(self) -> OllamaEmbeddings:
        if EmbeddingService._client_cache is None:
            EmbeddingService._client_cache = OllamaEmbeddings(
                model=current_app.config["OLLAMA_EMBED_MODEL"],
            )
        return EmbeddingService._client_cache

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.client.embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        return self.client.embed_query(text)
