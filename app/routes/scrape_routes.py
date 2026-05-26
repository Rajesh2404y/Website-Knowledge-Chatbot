from time import perf_counter

from flask import Blueprint, jsonify, render_template, request

from app.services.chunk_service import ChunkService
from app.services.cleaner_service import CleanerService
from app.services.scraper_service import ScraperService
from app.services.vector_service import VectorService
from app.utils.validators import validate_url


scrape_bp = Blueprint("scrape", __name__)


@scrape_bp.get("/")
def index():
    return render_template("index.html")


@scrape_bp.get("/favicon.ico")
def favicon():
    return "", 204


@scrape_bp.post("/scrape")
def scrape():
    payload = request.get_json(silent=True) or {}
    url = (payload.get("url") or "").strip()
    is_valid, error = validate_url(url)
    if not is_valid:
        return jsonify({"error": error}), 400

    try:
        started_at = perf_counter()
        scraped = ScraperService().scrape(url)
        cleaned_text = CleanerService().clean(scraped.text)
        chunks = ChunkService().split(cleaned_text)
        if not chunks:
            return jsonify({"error": "No readable website content was found."}), 422

        ingest_result = VectorService().ingest(scraped.url, scraped.title, chunks)
        return jsonify(
            {
                "message": "Website indexed successfully.",
                "url": scraped.url,
                "title": scraped.title,
                "collection": ingest_result["collection"],
                "chunk_count": ingest_result["chunk_count"],
                "scraped_at": scraped.scraped_at,
                "elapsed_seconds": round(perf_counter() - started_at, 2),
            }
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500
