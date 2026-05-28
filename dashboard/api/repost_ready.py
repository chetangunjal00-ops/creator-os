from fastapi import APIRouter
from pathlib import Path
import json

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

QUEUE_FILE = ROOT / "database" / "generation_queue.json"


@router.get("/api/repost-ready")
def get_repost_ready():

    if not QUEUE_FILE.exists():
        return {
            "success": False,
            "items": []
        }

    with open(QUEUE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    items = []

    for item in data:

        if item.get("status") == "repost_ready":
            items.append(item)

    return {
        "success": True,
        "count": len(items),
        "items": items
    }