import time
import subprocess

print("CREATOR OS COMPANION ACTIVE")

while True:
    print("\\nRunning planner...")
    subprocess.run(["python", "scripts/agent_planner.py"])

    print("\\nGenerating prompts...")
    subprocess.run(["python", "scripts/prompt_agent.py"])

    print("\\nScanning assets...")
    subprocess.run(["python", "scripts/asset_scanner.py"])

    print("\\nCycle complete.")
    print("Sleeping for 5 minutes...")

    time.sleep(300)