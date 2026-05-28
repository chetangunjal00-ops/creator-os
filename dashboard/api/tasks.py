from fastapi import APIRouter
from pydantic import BaseModel
from pathlib import Path
import json
import random

router = APIRouter()

TASKS_DB = Path(r"C:\AI_Influencer_OS\database\daily_tasks.json")


class TaskRequest(BaseModel):
    influencer: str
    task: str
    priority: str


@router.post("/api/tasks/create")
def create_task(request: TaskRequest):

    if TASKS_DB.exists():
        data = json.loads(TASKS_DB.read_text())
    else:
        data = []

    task = {
        "id": random.randint(100000, 999999),
        "influencer": request.influencer,
        "task": request.task,
        "priority": request.priority,
        "status": "pending"
    }

    data.append(task)

    TASKS_DB.write_text(json.dumps(data, indent=2))

    return {
        "success": True,
        "task": task
    }


@router.get("/api/tasks")
def get_tasks():

    if not TASKS_DB.exists():
        return []

    return json.loads(TASKS_DB.read_text())