from fastapi import APIRouter
from pathlib import Path
import json
import os

router = APIRouter()
OFM_DIR = Path(r"C:\OFM")

ROOT = Path(r"C:\Users\AI_Influencer_OS")
DATABASE_DIR = ROOT / "database"
ASSETS_FILE = DATABASE_DIR / "assets.json"


def load_assets():
    if not ASSETS_FILE.exists():
        return []

    try:
        with open(ASSETS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return []


@router.get("/api/assets")
def get_assets():
    return {
        "items": load_assets()
    }
@router.get("/archive/scan")
def scan_archive():

    results = []

    if not OFM_DIR.exists():
        return {"success": False, "error": "OFM folder not found"}

    for root, dirs, files in os.walk(OFM_DIR):

        for file in files:

            lower = file.lower()

            if lower.endswith((".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov")):

                full_path = str(Path(root) / file)

                influencer = "unknown"

                root_lower = root.lower()

                if any(x in root_lower for x in ["gianna", "giann", "gia"]):
                    influencer = "gianna"

                elif any(x in root_lower for x in ["fiona", "fio"]):
                    influencer = "fiona"

                elif any(x in root_lower for x in ["cress", "cressida", "cres"]):
                    influencer = "cressida"

                elif any(x in lower for x in ["gianna", "gia"]):
                    influencer = "gianna"

                elif any(x in lower for x in ["fiona", "fio"]):
                    influencer = "fiona"

                elif any(x in lower for x in ["cress", "cres"]):
                    influencer = "cressida"

                results.append({
                    "name": file,
                    "path": full_path,
                    "influencer": influencer,
                    "status": "archive",
                    "source": "ofm"
                })

    with open(DATABASE_DIR / "master_content_library.json", "w", encoding="utf-8") as file:
         json.dump(results, file, indent=2)

    return {
        "success": True,
        "count": len(results),
        "items": results
    }