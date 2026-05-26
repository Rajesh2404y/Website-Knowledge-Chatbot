from flask import current_app

from app.models.chat_history import ChatHistory
from app.services.llm_service import LLMService
from app.services.retrieval_service import RetrievalService


class ChatService:
    def __init__(
        self,
        retrieval_service: RetrievalService | None = None,
        llm_service: LLMService | None = None,
    ):
        self.retrieval_service = retrieval_service or RetrievalService()
        self.llm_service = llm_service or LLMService()

    @property
    def history(self) -> ChatHistory:
        return ChatHistory(current_app.config["CHAT_HISTORY_PATH"])

    def ask(self, collection_name: str, question: str) -> dict:
        history_store = self.history
        history = history_store.all()
        history_store.append("user", question)
        retrieval = self.retrieval_service.retrieve(collection_name, question)
        answer = self.llm_service.generate(question, retrieval["context"], history)
        assistant_message = history_store.append("assistant", answer, retrieval["sources"])
        return {
            "answer": answer,
            "sources": retrieval["sources"],
            "message": assistant_message,
        }

    def get_history(self) -> list[dict]:
        return self.history.all()

    def clear_history(self) -> None:
        self.history.clear()
