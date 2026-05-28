from fastapi import APIRouter
from pathlib import Path
import json

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

FILES = {
    "generation_queue": ROOT / "database" / "generation_queue.json",
    "repost_queue": ROOT / "database" / "repost_queue.json",
    "fanvue_queue": ROOT / "database" / "fanvue_queue.json",
    "master_library": ROOT / "database" / "master_content_library.json"
}


def count_items(path: Path):

    if not path.exists():
        return 0

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return len(data)

    except Exception:
        return 0


@router.get("/api/dashboard/stats")
def get_dashboard_stats():

    return {
        "generation_queue": count_items(FILES["generation_queue"]),
        "repost_queue": count_items(FILES["repost_queue"]),
        "fanvue_queue": count_items(FILES["fanvue_queue"]),
        "master_library": count_items(FILES["master_library"]),
        "system_status": "online"
    }