from fastapi import APIRouter
from pathlib import Path
import json
from datetime import datetime

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

QUEUE_FILE = ROOT / "database" / "generation_queue.json"


@router.get("/api/schedule/{item_id}")
def schedule_post(item_id: int):

    if not QUEUE_FILE.exists():
        return {
            "success": False
        }

    with open(QUEUE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    updated = False

    for item in data:

        if item.get("id") == item_id:

            item["status"] = "scheduled"
            item["scheduled_at"] = str(datetime.now())

            updated = True

    with open(QUEUE_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    return {
        "success": updated,
        "scheduled_id": item_id
    }