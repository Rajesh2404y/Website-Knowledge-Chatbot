import chromadb
from flask import current_app

from app.services.chunk_service import TextChunk
from app.services.embedding_service import EmbeddingService
from app.utils.helpers import source_id, stable_collection_name


class VectorService:
    _client_cache = None

    def __init__(self, embedding_service: EmbeddingService | None = None):
        self.embedding_service = embedding_service or EmbeddingService()

    @property
    def client(self):
        if VectorService._client_cache is None:
            VectorService._client_cache = chromadb.PersistentClient(
                path=current_app.config["CHROMA_DB_DIR"]
            )
        return VectorService._client_cache

    def ingest(self, url: str, title: str, chunks: list[TextChunk]) -> dict:
        collection_name = stable_collection_name(url)

        try:
            self.client.delete_collection(name=collection_name)
        except Exception:
            pass

        collection = self.client.create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine", "source_url": url, "title": title},
        )

        texts = [chunk.text for chunk in chunks]
        embeddings = self.embedding_service.embed_documents(texts)
        ids = [source_id(url, chunk.index) for chunk in chunks]
        metadatas = [
            {
                "url": url,
                "title": title,
                "chunk_index": chunk.index,
                "source_id": ids[index],
            }
            for index, chunk in enumerate(chunks)
        ]

        if texts:
            collection.add(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
            )

        return {
            "collection": collection_name,
            "chunk_count": len(chunks),
        }

    def search(self, collection_name: str, question: str, top_k: int | None = None) -> list[dict]:
        collection = self.client.get_collection(collection_name)
        query_embedding = self.embedding_service.embed_query(question)
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k or current_app.config["TOP_K"],
            include=["documents", "metadatas", "distances"],
        )

        matches = []
        for index, document in enumerate(results.get("documents", [[]])[0]):
            metadata = results.get("metadatas", [[]])[0][index]
            distance = results.get("distances", [[]])[0][index]
            matches.append(
                {
                    "text": document,
                    "metadata": metadata,
                    "score": round(1 - float(distance), 4),
                }
            )
        return matches
