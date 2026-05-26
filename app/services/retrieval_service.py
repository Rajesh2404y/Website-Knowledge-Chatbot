from app.services.vector_service import VectorService


class RetrievalService:
    def __init__(self, vector_service: VectorService | None = None):
        self.vector_service = vector_service or VectorService()

    def retrieve(self, collection_name: str, question: str, top_k: int | None = None) -> dict:
        matches = self.vector_service.search(collection_name, question, top_k)
        context_blocks = []
        sources = []

        for number, match in enumerate(matches, start=1):
            metadata = match["metadata"]
            context_blocks.append(
                f"[Source {number}] {metadata.get('title', 'Website')} "
                f"(chunk {metadata.get('chunk_index')})\n{match['text']}"
            )
            sources.append(
                {
                    "number": number,
                    "title": metadata.get("title", "Website"),
                    "url": metadata.get("url"),
                    "chunk_index": metadata.get("chunk_index"),
                    "score": match["score"],
                    "preview": match["text"][:240],
                }
            )

        return {"context": "\n\n".join(context_blocks), "sources": sources}
