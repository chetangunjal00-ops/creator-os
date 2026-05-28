from fastapi import APIRouter
from pathlib import Path
import json
import random

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

CLASSIFIED_FILE = ROOT / "database" / "classified_content.json"

FANVUE_FILE = ROOT / "database" / "fanvue_queue.json"


@router.get("/api/fanvue/generate")
def generate_fanvue_queue():

    if not CLASSIFIED_FILE.exists():
        return {
            "success": False,
            "error": "classified content missing"
        }

    with open(CLASSIFIED_FILE, "r", encoding="utf-8") as file:
        items = json.load(file)

    selected = random.sample(items, min(30, len(items)))

    queue = []

    for item in selected:

        queue.append({
            "id": random.randint(100000, 999999),
            "name": item["name"],
            "influencer": item.get("influencer"),
            "tags": item.get("tags", []),
            "platform": "fanvue",
            "status": "premium_queue"
        })

    with open(FANVUE_FILE, "w", encoding="utf-8") as file:
        json.dump(queue, file, indent=2)

    return {
        "success": True,
        "count": len(queue)
    }