from time import perf_counter

from flask import Blueprint, jsonify, request

from app.services.chat_service import ChatService


chat_bp = Blueprint("chat", __name__)


@chat_bp.post("/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    collection = payload.get("collection")
    question = (payload.get("question") or "").strip()

    if not collection:
        return jsonify({"error": "Scrape a website before chatting."}), 400
    if not question:
        return jsonify({"error": "Question is required."}), 400

    try:
        started_at = perf_counter()
        result = ChatService().ask(collection, question)
        result["elapsed_seconds"] = round(perf_counter() - started_at, 2)
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@chat_bp.get("/history")
def history():
    return jsonify({"history": ChatService().get_history()})


@chat_bp.delete("/history")
def clear_history():
    ChatService().clear_history()
    return jsonify({"message": "Chat history cleared."})
