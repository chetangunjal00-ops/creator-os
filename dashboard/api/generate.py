from fastapi import APIRouter
from pydantic import BaseModel
from pathlib import Path
import json
import random

router = APIRouter()

QUEUE = Path(r"C:\AI_Influencer_OS\database\generation_queue.json")


class GenerationRequest(BaseModel):
    influencer: str
    prompt: str


@router.post("/api/generate")
def generate(request: GenerationRequest):

    if QUEUE.exists():
        data = json.loads(QUEUE.read_text())
    else:
        data = []

    item = {
        "id": random.randint(100000, 999999),
        "influencer": request.influencer,
        "prompt": request.prompt,
        "status": "queued"
    }

    data.append(item)

    QUEUE.write_text(json.dumps(data, indent=2))

    return {
        "success": True,
        "job": item
    }