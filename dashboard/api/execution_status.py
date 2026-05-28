from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pathlib import Path
import json

router = APIRouter()

DB = Path("C:/AI_Influencer_OS/database/execution_queue.json")

@router.get("/api/execution-status")
def execution_status():

    if not DB.exists():
        return JSONResponse(content=[])

    data = json.loads(DB.read_text())

    return JSONResponse(content=data)