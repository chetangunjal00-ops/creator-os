from fastapi import APIRouter
from pathlib import Path
import json
import random

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

CLASSIFIED_FILE = ROOT / "database" / "classified_content.json"

REPOST_FILE = ROOT / "database" / "repost_queue.json"


@router.get("/api/repost/generate")
def generate_repost_queue():

    if not CLASSIFIED_FILE.exists():
        return {
            "success": False,
            "error": "classified content missing"
        }

    with open(CLASSIFIED_FILE, "r", encoding="utf-8") as file:
        items = json.load(file)

    selected = random.sample(items, min(50, len(items)))

    repost_queue = []

    for item in selected:

        repost_queue.append({
            "id": random.randint(100000, 999999),
            "name": item["name"],
            "influencer": item.get("influencer"),
            "tags": item.get("tags", []),
            "platform": "instagram",
            "status": "ready_for_repost"
        })

    with open(REPOST_FILE, "w", encoding="utf-8") as file:
        json.dump(repost_queue, file, indent=2)

    return {
        "success": True,
        "count": len(repost_queue)
    }