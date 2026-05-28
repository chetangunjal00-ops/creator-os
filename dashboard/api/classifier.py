from fastapi import APIRouter
from pathlib import Path
import json

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")
TAGS_FILE = ROOT / "database" / "content_tags.json"


@router.get("/api/classifier/tags")
def get_classifier_tags():

    if not TAGS_FILE.exists():
        return {
            "success": False,
            "error": "tags file missing"
        }

    with open(TAGS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return {
        "success": True,
        "data": data
    }