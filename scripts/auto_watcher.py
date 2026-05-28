from pathlib import Path
import shutil
import time
import json

WATCH_FOLDERS = [
    Path(r"C:\AI_Influencer_OS\incoming_auto"),
    Path(r"C:\AI_Influencer_OS\shared_sync")
]

PROCESSED = Path(r"C:\AI_Influencer_OS\processed_auto")

DATABASE = Path(r"C:\AI_Influencer_OS\database\auto_log.json")

GIANNA = ["gianna", "gia"]
FIONA = ["fiona", "fio"]
CRESSIDA = ["cress", "cressida"]

print("SMART WATCHER RUNNING...")

seen = set()

if not DATABASE.exists():
    DATABASE.write_text("[]")

while True:

    for watch_folder in WATCH_FOLDERS:

        for file in watch_folder.glob("*"):

            if "~syncthing" in file.name.lower():
                continue

            if file.is_file() and file not in seen:

                filename = file.name.lower()

                influencer = "unknown"

                if any(x in filename for x in GIANNA):
                    influencer = "gianna"

                elif any(x in filename for x in FIONA):
                    influencer = "fiona"

                elif any(x in filename for x in CRESSIDA):
                    influencer = "cressida"

                print(f"\nDetected: {file.name}")
                print(f"Influencer: {influencer}")

                influencer_folder = PROCESSED / influencer

                influencer_folder.mkdir(exist_ok=True)

                target = influencer_folder / file.name

                try:
                    shutil.move(str(file), str(target))

                except Exception as e:
                    print(f"Skipped: {e}")
                    continue

                print("Moved -> processed_auto")

                data = json.loads(DATABASE.read_text())

                data.append({
                    "name": file.name,
                    "influencer": influencer,
                    "status": "processed"
                })

                DATABASE.write_text(json.dumps(data, indent=2))

                print("Database updated")

                seen.add(target)

    time.sleep(3)