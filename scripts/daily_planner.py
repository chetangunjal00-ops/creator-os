from pathlib import Path
import json
from datetime import datetime

TASKS_DB = Path(r"C:\AI_Influencer_OS\database\daily_tasks.json")

today = datetime.now().strftime("%Y-%m-%d")

default_tasks = [

    {
        "title": "Generate 5 luxury prompts",
        "influencer": "Gianna",
        "priority": "high"
    },

    {
        "title": "Create 3 goth aesthetic concepts",
        "influencer": "Fiona",
        "priority": "normal"
    },

    {
        "title": "Review storyline continuity",
        "influencer": "Cressida",
        "priority": "high"
    }

]

if TASKS_DB.exists():
    data = json.loads(TASKS_DB.read_text())

else:
    data = []

existing_titles = {
    task["title"]
    for task in data
    if task.get("day") == today
}

for task in default_tasks:

    if task["title"] not in existing_titles:

        data.append({

            "id": str(len(data) + 1),

            "day": today,

            "title": task["title"],

            "influencer": task["influencer"],

            "category": "daily",

            "priority": task["priority"],

            "notes": "",

            "status": "open",

            "created_at": datetime.now().isoformat(),

            "updated_at": datetime.now().isoformat()

        })

TASKS_DB.write_text(json.dumps(data, indent=2))

print("Daily planner complete")