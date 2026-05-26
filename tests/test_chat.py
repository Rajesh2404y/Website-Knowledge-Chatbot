from app.models.chat_history import ChatHistory


def test_chat_history_persists_messages():
    history = ChatHistory("scraped_data/test_history.json")
    history.clear()

    history.append("user", "Hello")
    history.append("assistant", "Hi", [{"number": 1}])

    messages = history.all()
    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["sources"] == [{"number": 1}]
    history.clear()
