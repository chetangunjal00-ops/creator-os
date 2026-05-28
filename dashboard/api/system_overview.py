from fastapi import APIRouter
from pathlib import Path
import json
from datetime import datetime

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


@router.get("/api/system/overview")
def system_overview():

    database_file = Path(r"C:\AI_Influencer_OS\database\auto_log.json")

    asset_count = 0

    if database_file.exists():
        data = json.loads(database_file.read_text())
        asset_count = len(data)

    return {
        "timestamp": str(datetime.now()),
        "system_status": "online",
        "generation_queue": count_items(FILES["generation_queue"]),
        "repost_queue": count_items(FILES["repost_queue"]),
        "fanvue_queue": count_items(FILES["fanvue_queue"]),
        "master_library": asset_count,
        "automation_mode": "semi_autonomous",
        "active_agents": 4
    }