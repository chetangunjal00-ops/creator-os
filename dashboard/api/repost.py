from fastapi import APIRouter
from pathlib import Path
import json
from datetime import datetime

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

QUEUE_FILE = ROOT / "database" / "generation_queue.json"


@router.get("/api/repost/{item_id}")
def repost_ready(item_id: int):

    if not QUEUE_FILE.exists():
        return {
            "success": False
        }

    with open(QUEUE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    updated = False

    for item in data:

        if item.get("id") == item_id:

            item["status"] = "repost_ready"
            item["repost_ready_at"] = str(datetime.now())

            updated = True

    with open(QUEUE_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    return {
        "success": updated,
        "repost_ready_id": item_id
    }