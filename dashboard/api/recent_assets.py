from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pathlib import Path
import json

router = APIRouter()

ASSETS_FILE = Path(r"C:\AI_Influencer_OS\database\assets.json")


@router.get("/api/assets/recent")
def recent_assets():

    if not ASSETS_FILE.exists():
        return JSONResponse(content=[])

    try:
        data = json.loads(ASSETS_FILE.read_text(encoding="utf-8"))

        recent = data[-8:]
        recent.reverse()

        return JSONResponse(content=recent)

    except Exception as e:
        return JSONResponse(content={
            "error": str(e)
        })