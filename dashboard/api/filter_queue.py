from fastapi import APIRouter
from pathlib import Path
import json

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

QUEUE_FILE = ROOT / "database" / "generation_queue.json"


@router.get("/api/filter/{influencer}")
def filter_queue(influencer: str):

    if not QUEUE_FILE.exists():
        return {
            "success": False
        }

    with open(QUEUE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    filtered = [
        item for item in data
        if item.get("influencer", "").lower() == influencer.lower()
    ]

    return {
        "success": True,
        "count": len(filtered),
        "items": filtered[:50]
    }