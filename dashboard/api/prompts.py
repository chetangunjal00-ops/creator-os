from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pathlib import Path
import json

router = APIRouter()

PROMPTS_DB = Path("C:/AI_Influencer_OS/database/prompt_queue.json")

@router.get("/api/prompts")
def get_prompts():

    if not PROMPTS_DB.exists():
        return JSONResponse(content=[])

    data = json.loads(PROMPTS_DB.read_text())

    return JSONResponse(content=data[:12])