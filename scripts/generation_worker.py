from pathlib import Path
import json
import time
from datetime import datetime

QUEUE = Path("C:\\AI_Influencer_OS\\database\\execution_queue.json")

OUTPUT = Path(r"C:\AI_Influencer_OS\database\generation_log.json")

print("GENERATION WORKER RUNNING...")

if not QUEUE.exists():
    QUEUE.write_text("[]")

if not OUTPUT.exists():
    OUTPUT.write_text("[]")

processed = set()

while True:

    try:

        queue_data = json.loads(QUEUE.read_text())

        output_data = json.loads(OUTPUT.read_text())

        for item in queue_data:

            item_id = item.get("id")

            if item_id in processed:
                continue

            print(f"\nGenerating for: {item['influencer']}")
            print(f"Prompt: {item['prompt']}")

            result = {
                "id": item_id,
                "influencer": item["influencer"],
                "prompt": item["prompt"],
                "status": "generated",
                "timestamp": str(datetime.now())
            }

            output_data.append(result)

            OUTPUT.write_text(json.dumps(output_data, indent=2))

            processed.add(item_id)

            print("Generation complete")

    except Exception as e:

        print(f"ERROR: {e}")

    time.sleep(5)