from fastapi import APIRouter
from pathlib import Path
import json

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

QUEUE_FILE = ROOT / "database" / "generation_queue.json"


@router.get("/api/approved")
def approved_items():

    if not QUEUE_FILE.exists():
        return {
            "success": False,
            "items": []
        }

    with open(QUEUE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    approved = []

    for item in data:

        if item.get("status") == "approved":
            approved.append(item)

    return {
        "success": True,
        "count": len(approved),
        "items": approved
    }