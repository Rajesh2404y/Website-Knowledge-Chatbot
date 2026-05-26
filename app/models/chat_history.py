from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from uuid import uuid4


@dataclass
class ChatMessage:
    id: str
    role: str
    content: str
    timestamp: str
    sources: list[dict] | None = None


class ChatHistory:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def all(self) -> list[dict]:
        if not self.path.exists():
            return []
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []

    def append(self, role: str, content: str, sources: list[dict] | None = None) -> dict:
        message = ChatMessage(
            id=str(uuid4()),
            role=role,
            content=content,
            timestamp=datetime.now(timezone.utc).isoformat(),
            sources=sources,
        )
        messages = self.all()
        messages.append(asdict(message))
        self.path.write_text(json.dumps(messages, indent=2), encoding="utf-8")
        return asdict(message)

    def clear(self) -> None:
        self.path.write_text("[]", encoding="utf-8")
