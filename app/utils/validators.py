from urllib.parse import urlparse


def validate_url(url: str) -> tuple[bool, str]:
    if not url or not isinstance(url, str):
        return False, "URL is required."

    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        return False, "URL must start with http:// or https://."
    if not parsed.netloc:
        return False, "URL must include a valid host."

    return True, ""
