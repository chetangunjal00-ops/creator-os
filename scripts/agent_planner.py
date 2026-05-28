from pathlib import Path
import json
import random
from datetime import datetime

TASKS_DB = Path(r"C:\AI_Influencer_OS\database\daily_tasks.json")

INFLUENCERS = {
    "gianna": [
        "Create 3 luxury rooftop prompts",
        "Generate tattoo fashion concepts",
        "Create beauty close-up prompt pack",
        "Plan luxury mirror selfie shots",
        "Write elegant caption variations"
    ],

    "fiona": [
        "Create gothic neon prompts",
        "Generate anime gaming concepts",
        "Write dark feminine captions",
        "Plan alternative fashion reel ideas",
        "Create cyberpunk moodboard prompts"
    ],

    "cressida": [
        "Create gym progression prompts",
        "Generate discipline quote carousel",
        "Write fitness motivation captions",
        "Plan wellness reel concepts",
        "Create meal-prep storyline ideas"
    ]
}

print("AGENT PLANNER RUNNING...")

today = datetime.now().strftime("%Y-%m-%d")

tasks = []

for influencer, ideas in INFLUENCERS.items():

    selected = random.sample(ideas, 2)

    for idea in selected:

        task = {
            "id": random.randint(10000, 99999),
            "influencer": influencer,
            "task": idea,
            "priority": random.choice(["normal", "high"]),
            "status": "pending",
            "created": today
        }

        tasks.append(task)

TASKS_DB.write_text(json.dumps(tasks, indent=2))

print("Daily tasks generated.")