from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from flask import current_app


@dataclass
class ScrapeResult:
    url: str
    title: str
    text: str
    scraped_at: str


class ScraperService:
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
    )

    def scrape(self, url: str) -> ScrapeResult:
        response = requests.get(
            url,
            headers={"User-Agent": self.USER_AGENT},
            timeout=current_app.config["REQUEST_TIMEOUT_SECONDS"],
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, self._best_parser())
        for tag in soup(["script", "style", "noscript", "svg", "canvas", "iframe"]):
            tag.decompose()

        title = soup.title.string.strip() if soup.title and soup.title.string else url
        main = soup.find("main") or soup.find("article") or soup.body or soup
        text = main.get_text(separator="\n", strip=True)
        text = text[: current_app.config["MAX_SCRAPE_CHARS"]]

        result = ScrapeResult(
            url=url,
            title=title,
            text=text,
            scraped_at=datetime.now(timezone.utc).isoformat(),
        )
        self._persist_raw(result)
        return result

    def _persist_raw(self, result: ScrapeResult) -> None:
        host = urlparse(result.url).netloc.replace(":", "_")
        filename = f"{host}_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}.txt"
        path = Path(current_app.config["SCRAPED_DATA_DIR"]) / filename
        path.write_text(
            f"URL: {result.url}\nTITLE: {result.title}\nSCRAPED_AT: {result.scraped_at}\n\n{result.text}",
            encoding="utf-8",
        )

    @staticmethod
    def _best_parser() -> str:
        try:
            import lxml  # noqa: F401

            return "lxml"
        except ImportError:
            return "html.parser"
