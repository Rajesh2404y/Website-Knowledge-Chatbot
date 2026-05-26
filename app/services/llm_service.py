from flask import current_app
from langchain_ollama import ChatOllama


class LLMService:
    _client_cache: ChatOllama | None = None

    def __init__(self):
        pass

    @property
    def client(self) -> ChatOllama:
        if LLMService._client_cache is None:
            LLMService._client_cache = ChatOllama(
                model=current_app.config["OLLAMA_LLM_MODEL"],
                base_url=current_app.config["OLLAMA_BASE_URL"],
                temperature=0.2,
                num_ctx=current_app.config["LLM_NUM_CTX"],
                num_predict=current_app.config["LLM_NUM_PREDICT"],
                keep_alive="10m",
            )
        return LLMService._client_cache

    def generate(self, question: str, context: str, history: list[dict]) -> str:
        compact_history = "\n".join(
            f"{item['role'].title()}: {item['content']}"
            for item in history[-4:]
            if item.get("content")
        )
        messages = [
            (
                "system",
                "Answer from the retrieved website context. Be concise. If the answer is "
                "not in the context, say the website content does not mention it. Cite "
                "source numbers when useful.",
            ),
            (
                "human",
                f"Conversation so far:\n{compact_history or 'No previous messages.'}\n\n"
                f"Retrieved website context:\n{context or 'No context retrieved.'}\n\n"
                f"User question: {question}\n\n/no_think",
            ),
        ]
        response = self.client.invoke(messages)
        return response.content if hasattr(response, "content") else str(response)
