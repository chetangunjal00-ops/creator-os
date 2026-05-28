from fastapi import APIRouter
from pathlib import Path
import json
import random

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

QUEUE_FILE = ROOT / "database" / "generation_queue.json"


@router.get("/api/recycle/run")
def recycle_content():

    if not QUEUE_FILE.exists():
        return {
            "success": False
        }

    with open(QUEUE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    recycled = 0

    for item in data:

        if item.get("status") == "repost_ready":

            item["status"] = "queued"
            item["recycled"] = True
            item["platform"] = random.choice([
                "instagram",
                "fanvue"
            ])

            recycled += 1

    with open(QUEUE_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    return {
        "success": True,
        "recycled": recycled
    }