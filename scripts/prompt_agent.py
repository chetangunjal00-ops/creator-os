import json
import random
from pathlib import Path
from datetime import datetime

DB = Path("C:/AI_Influencer_OS/database/prompt_queue.json")
EXECUTION_DB = Path("C:/AI_Influencer_OS/database/execution_queue.json")

PROMPTS = {
    "gianna": [
        "Luxury rooftop portrait at sunset",
        "Mirror selfie in luxury penthouse",
        "High fashion street photography",
        "Luxury beauty cinematic close-up",
        "Golden hour luxury dress shoot"
    ],

    "fiona": [
        "Dark anime gaming room aesthetic",
        "Goth fashion portrait with neon lights",
        "Alternative cyberpunk mirror selfie",
        "Anime-inspired streetwear portrait",
        "Moody gothic cinematic portrait"
    ],

    "cressida": [
        "Luxury fitness gym portrait",
        "Discipline motivational reel concept",
        "Healthy meal prep cinematic shot",
        "Athletic rooftop sunrise portrait",
        "Gym progress lifestyle content"
    ]
}

queue = []
execution_queue = []

for influencer, prompts in PROMPTS.items():
    for prompt in random.sample(prompts, 2):
        queue.append({
            "id": random.randint(10000, 99999),
            "influencer": influencer,
            "prompt": prompt,
            "status": "ready",
            "created": str(datetime.now())
        })

execution_queue.append({
    "influencer": influencer,
    "prompt": prompt,
    "status": "waiting",
    "engine": "flux",
    "created": str(datetime.now())
})

DB.write_text(json.dumps(queue, indent=2))
EXECUTION_DB.write_text(json.dumps(execution_queue, indent=2))

print("PROMPT QUEUE GENERATED")