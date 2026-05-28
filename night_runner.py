import requests
import time

BASE_URL = "http://127.0.0.1:8010"

tasks = [
    "/archive/scan",
    "/api/classifier/run",
    "/api/queue/generate",
    "/api/recycle/run",
    "/api/agents/report"
]

print("\n=== AI Influencer OS Automation ===\n")

for task in tasks:

    try:

        response = requests.get(BASE_URL + task)

        print(f"{task} -> {response.status_code}")

    except Exception as e:

        print(f"ERROR: {e}")

    time.sleep(2)

print("\n=== Automation Complete ===")