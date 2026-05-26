from flask import Blueprint, jsonify


upload_bp = Blueprint("upload", __name__)


@upload_bp.post("/upload")
def upload():
    return jsonify(
        {
            "message": "Upload support is reserved for future document ingestion. Use /scrape for websites."
        }
    ), 501
