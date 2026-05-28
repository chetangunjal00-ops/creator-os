import time
import subprocess

print("LIVE AGENT SYSTEM STARTED")

while True:
    print("Running planners...")

    subprocess.run("python scripts/agent_planner.py", shell=True)
    subprocess.run("python scripts/daily_planner.py", shell=True)

    print("Sleeping for 5 minutes...")
    time.sleep(300)