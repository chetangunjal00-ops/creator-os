from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
import json
from datetime import datetime
from pathlib import Path

WATCH_FOLDER = r"C:/Users/AI_Influencer_OS/incoming_downloads"
STATUS_FILE = Path(r"C:/Users/AI_Influencer_OS/logs/watcher_status.json")


def write_status(state="running", last_event=None):
    STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATUS_FILE.write_text(json.dumps({
        "state": state,
        "last_seen": datetime.now().isoformat(timespec="seconds"),
        "watch_folder": WATCH_FOLDER,
        "last_event": last_event,
    }, indent=2) + "\n", encoding="utf-8")

class Watcher(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            print(f"New file detected: {event.src_path}")
            write_status(last_event=event.src_path)

if __name__ == "__main__":
    observer = Observer()
    observer.schedule(Watcher(), WATCH_FOLDER, recursive=False)
    observer.start()
    write_status()

    print("Watching incoming_downloads...")

    try:
        while True:
            write_status()
            time.sleep(1)
    except KeyboardInterrupt:
        write_status(state="stopping")
        observer.stop()

    observer.join()
