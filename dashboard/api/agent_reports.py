from fastapi import APIRouter
from pathlib import Path
import json
from datetime import datetime

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

REPORT_FILE = ROOT / "database" / "agent_report.json"

QUEUE_FILE = ROOT / "database" / "generation_queue.json"
REPOST_FILE = ROOT / "database" / "repost_queue.json"
FANVUE_FILE = ROOT / "database" / "fanvue_queue.json"


def count_items(path: Path):

    if not path.exists():
        return 0

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return len(data)

    except Exception:
        return 0


@router.get("/api/agents/report")
def generate_agent_report():

    report = {
        "timestamp": str(datetime.now()),
        "generation_queue": count_items(QUEUE_FILE),
        "repost_queue": count_items(REPOST_FILE),
        "fanvue_queue": count_items(FANVUE_FILE),
        "system_status": "operational"
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    return report