from dataclasses import dataclass

from flask import current_app
from langchain_text_splitters import RecursiveCharacterTextSplitter


@dataclass
class TextChunk:
    index: int
    text: str


class ChunkService:
    def split(self, text: str) -> list[TextChunk]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=current_app.config["CHUNK_SIZE"],
            chunk_overlap=current_app.config["CHUNK_OVERLAP"],
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        return [
            TextChunk(index=index, text=chunk)
            for index, chunk in enumerate(splitter.split_text(text))
            if chunk.strip()
        ]
