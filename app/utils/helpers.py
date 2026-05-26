import hashlib
import re
from urllib.parse import urlparse


def stable_collection_name(url: str) -> str:
    parsed = urlparse(url)
    host = re.sub(r"[^a-zA-Z0-9_-]+", "_", parsed.netloc.lower()).strip("_")
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
    return f"site_{host}_{digest}"[:63]


def source_id(url: str, index: int) -> str:
    digest = hashlib.sha256(f"{url}:{index}".encode("utf-8")).hexdigest()[:16]
    return f"chunk_{digest}"
