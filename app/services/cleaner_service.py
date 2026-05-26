import re


class CleanerService:
    def clean(self, text: str) -> str:
        text = text.replace("\u00a0", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        lines = [line.strip() for line in text.splitlines()]
        lines = [line for line in lines if line and not self._is_low_signal(line)]
        cleaned = "\n".join(lines)
        return re.sub(r"[^\S\n]+", " ", cleaned).strip()

    @staticmethod
    def _is_low_signal(line: str) -> bool:
        lowered = line.lower()
        boilerplate = {
            "cookie",
            "privacy policy",
            "terms of use",
            "all rights reserved",
            "subscribe",
        }
        return len(line) < 2 or any(token == lowered for token in boilerplate)
