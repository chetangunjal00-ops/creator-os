# AI Influencer OS Dashboard

Local FastAPI dashboard for workflow management, task reminders, asset visibility, prompt archives, metadata tracking, and productivity tracking.

## Run

From `C:\Users\AI_Influencer_OS`:

```powershell
python -m pip install -r dashboard\requirements.txt
python -m uvicorn dashboard.app:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.


## Daily Task API

Daily tasks are stored in `database\daily_tasks.json`.

Available endpoints:

- `GET /api/daily-tasks` lists today's daily tasks.
- `GET /api/daily-tasks?day=YYYY-MM-DD` lists tasks for a specific day.
- `POST /api/daily-tasks` creates a daily task. Fields: `title`, optional `day`, `influencer`, `category`, `priority`, and `notes`.
- `PATCH /api/daily-tasks/{daily_task_id}` updates a daily task.
- `PATCH /api/daily-tasks/{daily_task_id}/done` marks a daily task done.

Daily tasks are reminders and workflow helpers only. They do not automate posting.


## Influencer Pages

Separate local pages are available for each current influencer:

- `GET /influencers/gianna`
- `GET /influencers/fiona`
- `GET /influencers/cressida`

Page data is available through:

- `GET /api/influencers/{influencer_name}`

Each page uses the shared dark dashboard layout with a unique muted accent theme, local asset sections, prompt archive section, and recent content section.
## Asset Logging API

Simple detected asset logs are stored in `database\assets.json`.

Available endpoints:

- `GET /api/assets` lists detected asset log records.
- `POST /api/assets/scan` scans local OS asset folders and saves detected files into `assets.json`.

Each asset log record stores `timestamp`, `last_seen_at`, `filename`, `extension`, `path`, `asset_type`, and placeholder tagging fields: `influencer`, `influencer_tag_status`, and `tags`.

The scanner only adds or refreshes records. It does not delete files or remove old log records.
## Metadata Tracking

Metadata is stored in `database\asset_metadata.json`.

Available endpoints:

- `GET /api/metadata` lists tracked metadata records.
- `POST /api/metadata` manually registers metadata for one local file path.
- `PATCH /api/metadata/{metadata_id}` updates status, tags, notes, source prompt, project, type, or influencer.
- `POST /api/metadata/scan` scans local OS asset folders and adds new metadata records for discovered files.

The scanner only adds or refreshes metadata records. It does not delete records for missing files.

## Guardrails

- No automated posting.
- No image or video generation.
- No replacement of creative decisions.
- Local support infrastructure only.



