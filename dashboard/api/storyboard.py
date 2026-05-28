from fastapi import APIRouter
from pathlib import Path

router = APIRouter()

ROOT = Path(r"C:\Users\AI_Influencer_OS")

TEMPLATE_FILE = ROOT / "storyboard_engine" / "templates" / "seedance_storyboard_template.txt"


@router.get("/api/storyboard/template")
def get_storyboard_template():

    if not TEMPLATE_FILE.exists():
        return {
            "success": False,
            "error": "template not found"
        }

    content = TEMPLATE_FILE.read_text(encoding="utf-8")

    return {
        "success": True,
        "template": content
    }