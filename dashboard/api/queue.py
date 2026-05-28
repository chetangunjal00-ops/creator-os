from fastapi import APIRouter
from pathlib import Path
import json
import random

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

CLASSIFIED_FILE = ROOT / "database" / "classified_content.json"

QUEUE_FILE = ROOT / "database" / "generation_queue.json"


@router.get("/api/queue/generate")
def generate_queue():

    if not CLASSIFIED_FILE.exists():
        return {
            "success": False,
            "error": "classified content missing"
        }

    with open(CLASSIFIED_FILE, "r", encoding="utf-8") as file:
        items = json.load(file)

    queue = []

    for item in items[:100]:

        queue.append({
            "id": random.randint(100000, 999999),
            "name": item["name"],
            "influencer": item.get("influencer"),
            "tags": item.get("tags", []),
            "status": "queued",
            "platform": "instagram"
        })

    with open(QUEUE_FILE, "w", encoding="utf-8") as file:
        json.dump(queue, file, indent=2)

    return {
        "success": True,
        "queued": len(queue)
    }