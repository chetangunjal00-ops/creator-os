from fastapi import APIRouter
from pathlib import Path
import json

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

QUEUE_FILE = ROOT / "database" / "generation_queue.json"


@router.get("/api/queue/live")
def get_live_queue():

    if not QUEUE_FILE.exists():
        return {
            "success": False,
            "error": "queue missing"
        }

    with open(QUEUE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return {
        "success": True,
        "count": len(data),
        "items": data[:25]
    }