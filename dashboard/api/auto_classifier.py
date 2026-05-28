from fastapi import APIRouter
from pathlib import Path
import json

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

MASTER_LIBRARY = ROOT / "database" / "master_content_library.json"

OUTPUT_FILE = ROOT / "database" / "classified_content.json"


def classify_item(name: str):

    lower = name.lower()

    tags = []

    if "gym" in lower:
        tags.append("gym")

    if "mirror" in lower:
        tags.append("mirror")

    if "bikini" in lower:
        tags.append("bikini")

    if "goth" in lower:
        tags.append("goth")

    if "tattoo" in lower:
        tags.append("tattoo")

    if "beach" in lower:
        tags.append("beach")

    if "luxury" in lower:
        tags.append("luxury")

    return tags


@router.get("/api/classifier/run")
def run_classifier():

    if not MASTER_LIBRARY.exists():
        return {
            "success": False,
            "error": "master library missing"
        }

    with open(MASTER_LIBRARY, "r", encoding="utf-8") as file:
        items = json.load(file)

    results = []

    for item in items:

        item["tags"] = classify_item(item["name"])

        results.append(item)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    return {
        "success": True,
        "count": len(results)
    }