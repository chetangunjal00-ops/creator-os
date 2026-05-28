from pathlib import Path
import json
from datetime import datetime

ROOT = Path(r"C:\AI_Influencer_OS")

PROCESSED = ROOT / "processed_auto"

ASSETS_DB = ROOT / "database" / "assets.json"

print("ASSET SCANNER RUNNING...")

assets = []

if ASSETS_DB.exists():

    try:
        assets = json.loads(ASSETS_DB.read_text())

    except:
        assets = []

known_paths = {x.get("path") for x in assets}

for influencer_folder in PROCESSED.glob("*"):

    if not influencer_folder.is_dir():
        continue

    influencer = influencer_folder.name

    for file in influencer_folder.glob("*"):

        if str(file) in known_paths:
            continue

        asset = {
            "filename": file.name,
            "path": str(file),
            "influencer": influencer,
            "extension": file.suffix,
            "created": str(datetime.now()),
            "tags": []
        }

        assets.append(asset)

        print(f"Logged: {file.name}")

ASSETS_DB.write_text(json.dumps(assets, indent=2))

print("ASSET DATABASE UPDATED")