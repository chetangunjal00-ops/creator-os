from __future__ import annotations

import json
import os
import shutil
import socket
import urllib.error
import urllib.request
import zipfile
import ctypes
try:
    import requests  # type: ignore
except Exception:  # pragma: no cover - fallback when requests isn't available in environment
    # Provide a minimal fallback so tooling that inspects imports doesn't fail.
    from typing import Any

    requests: Any = None
import subprocess
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

try:
    from fastapi import FastAPI, Request, Query  # type: ignore[import]
    from fastapi.middleware.cors import CORSMiddleware  # type: ignore[import]
    from fastapi import HTTPException  # type: ignore[import]
    from fastapi.responses import FileResponse, HTMLResponse  # type: ignore[import]
    from fastapi.staticfiles import StaticFiles  # type: ignore[import]
    from pathlib import Path 
    import json
    from fastapi.responses import JSONResponse
except Exception:  # pragma: no cover - fallback when fastapi isn't available in environment
    from typing import Any
    FastAPI = Any
    Request = Any
    CORSMiddleware = Any
    HTTPException = Any
    FileResponse = Any
    HTMLResponse = Any
    StaticFiles = Any

    def Query(default=None, **kwargs):
        return default

try:
    from pydantic import BaseModel, Field  # type: ignore[import]
except Exception:  # pragma: no cover - fallback when pydantic isn't available in environment
    class Field:
        def __init__(self, default=None, **kwargs):
            self.default = default
            self.kwargs = kwargs

        def __repr__(self):
            return f"Field(default={self.default!r}, kwargs={self.kwargs!r})"

    class BaseModel:
        def __init__(self, **data):
            for key, value in data.items():
                setattr(self, key, value)

        def dict(self, *args, **kwargs):
            return self.__dict__.copy()

        def json(self, *args, **kwargs):
            import json as _json
            return _json.dumps(self.dict())

        def __repr__(self):
            return f"{self.__class__.__name__}({self.__dict__})"

from dashboard.api.assets import router as assets_router
from dashboard.api.storyboard import router as storyboard_router
from dashboard.api.classifier import router as classifier_router
from dashboard.api.auto_classifier import router as auto_classifier_router
from dashboard.api.queue import router as queue_router
from dashboard.api.repost_engine import router as repost_router
from dashboard.api.fanvue_engine import router as fanvue_router
from dashboard.api.agent_reports import router as report_router
from dashboard.api.dashboard_stats import router as stats_router
from dashboard.api.filter_queue import router as filter_router
from dashboard.api.approve_queue import router as approve_router
from dashboard.api.approved import router as approved_router
from dashboard.api.scheduler import router as scheduler_router
from dashboard.api.scheduled import router as scheduled_router
from dashboard.api.publisher import router as publisher_router
from dashboard.api.published import router as published_router
from dashboard.api.repost import router as repost_router
from dashboard.api.generate import router as generate_router
from dashboard.api.tasks import router as tasks_router
from dashboard.api.prompts import router as prompts_router
from dashboard.api.execution_status import router as execution_router
try:
    from dashboard.api.repost_ready import router as repost_ready_router
except Exception:
    # Fallback stub router if module is missing to avoid import errors in dev/editor
    from fastapi import APIRouter  # type: ignore

    repost_ready_router = APIRouter()
from dashboard.api.recycle_engine import router as recycle_router
from dashboard.api.system_overview import router as overview_router
from dashboard.api.tasks import router as tasks_router
from dashboard.api.recent_assets import router as recent_assets_router
from dashboard.ai_adapters import (
    build_provider_summaries,
    mock_prompt_response,
    mock_workflow_action,
    provider_hook_points,
    create_runtime_task
)

ROOT = Path(__file__).resolve().parent.parent
INCOMING_DIR = ROOT / "incoming_downloads"
OFM_DIR = Path(r"C:\OFM")
DASHBOARD_DIR = ROOT / "dashboard"
DATABASE_DIR = ROOT / "database"
TASKS_FILE = DATABASE_DIR / "dashboard_tasks.json"
METADATA_FILE = DATABASE_DIR / "asset_metadata.json"
ASSETS_FILE = DATABASE_DIR / "assets.json"
DAILY_TASKS_FILE = DATABASE_DIR / "daily_tasks.json"
PROMPTS_FILE = DATABASE_DIR / "prompts.json"
ASSET_LINKS_FILE = DATABASE_DIR / "asset_links.json"
WORKFLOW_FILE = DATABASE_DIR / "workflow_boards.json"
CONTENT_CALENDAR_FILE = DATABASE_DIR / "content_calendar.json"
SETTINGS_FILE = DATABASE_DIR / "creator_settings.json"
EXPORTS_FILE = DATABASE_DIR / "export_records.json"
WORKFLOW_RELATIONS_FILE = DATABASE_DIR / "workflow_relations.json"
ANALYTICS_CACHE_FILE = DATABASE_DIR / "analytics_cache.json"
AI_MODEL_REGISTRY_FILE = DATABASE_DIR / "ai_model_registry.json"
AI_GENERATION_QUEUE_FILE = DATABASE_DIR / "ai_generation_queue.json"
AI_MEMORY_FILE = DATABASE_DIR / "ai_memory.json"
PROMPT_TEMPLATES_FILE = DATABASE_DIR / "prompt_templates.json"
CAPTION_LIBRARY_FILE = DATABASE_DIR / "caption_library.json"
CONTENT_QUEUE_FILE = DATABASE_DIR / "content_queue.json"
HASHTAG_LIBRARY_FILE = DATABASE_DIR / "hashtag_library.json"
BACKUP_DIR = DATABASE_DIR / "backups"
BACKUP_MARKER_FILE = BACKUP_DIR / "_last_auto_backup.json"
WATCHER_HEARTBEAT_FILE = ROOT / "logs" / "watcher_status.json"
MANIFEST_FILE = DASHBOARD_DIR / "static" / "manifest.json"
SERVICE_WORKER_FILE = DASHBOARD_DIR / "static" / "service-worker.js"
INFLUENCERS = ("Gianna", "Fiona", "Cressida")
TRACKED_FOLDERS = (
    "images",
    "videos",
    "reels",
    "stories",
    "prompts",
    "references",
    "products",
    "exports",
)
GLOBAL_TRACKED_FOLDERS = ("incoming_downloads", "prompts", "videos", "exports", "reels", "references", "archive")
GLOBAL_ASSET_BROWSER_FOLDERS = ("incoming_downloads", "videos", "exports", "reels", "references")
PROMPT_EXTENSIONS = {".md", ".txt"}
FOLDER_SHORTCUTS = {
    "incoming-downloads": ROOT / "incoming_downloads",
    "gianna": ROOT / "gianna",
    "fiona": ROOT / "fiona",
    "cressida": ROOT / "cressida",
    "exports": ROOT / "exports",
}
EXPORT_PACKS_DIR = ROOT / "exports" / "packs"

MEDIA_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp", ".gif",
    ".mp4", ".mov", ".mkv", ".webm",
    ".txt", ".md", ".json", ".csv", ".pdf",
}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm"}
ASSET_BROWSER_FOLDERS = ("images", "videos", "reels", "stories", "references", "products", "exports")
ASSET_BROWSER_EXTENSIONS = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS
ASSET_UPLOAD_FOLDERS = ("images", "videos", "reels", "references", "exports")
GENERATION_STATUSES = ("raw", "selected", "edited", "exported", "posted", "archived")
GENERATION_STATUS_ALIASES = {"draft": "raw", "approved": "edited"}
DEFAULT_GENERATION_STATUS = "raw"
WORKFLOW_STAGES = ("idea", "prompting", "generating", "reviewing", "editing", "scheduled", "published")
WORKFLOW_STAGE_ALIASES = {
    "ideas": "idea",
    "ideation": "idea",
    "review": "reviewing",
    "posting": "scheduled",
    "posted": "published",
    "archived": "published",
}
CALENDAR_STATUSES = ("idea", "planned", "generating", "editing", "ready", "published", "archived")
CALENDAR_STATUS_ALIASES = {"draft": "generating", "posted": "published"}
CALENDAR_PLATFORMS = ("Instagram", "Fanvue", "TikTok", "X")
EXPORT_PRESETS = ("Instagram", "Fanvue", "TikTok", "Archive")
EXPORT_STATUSES = ("queued", "preparing", "ready", "scheduled", "exported", "history")
PRIORITY_LEVELS = ("low", "normal", "high", "urgent")
AI_PROVIDERS = ("Ollama", "OpenClaw", "Stable Diffusion", "Flux", "ComfyUI", "Local API", "External API")
AI_CAPABILITIES = ("image", "video", "text", "caption", "tagging")
AI_CONNECTION_STATES = ("online", "offline")
AI_QUEUE_STATUSES = ("queued", "running", "completed", "failed", "cancelled")
AI_PROMPT_ACTIONS = ("generate_variations", "expand_prompt", "clean_prompt", "convert_to_cinematic")
AI_WORKFLOW_ACTIONS = ("auto_tag_asset", "suggest_caption", "suggest_hashtags", "suggest_scheduling", "generate_title", "detect_content_category")
AI_STYLE_PRESETS = ("cinematic", "editorial", "luxury", "documentary", "social-native")
CONTENT_TYPES = (
    "reel",
    "photo",
    "carousel",
    "story",
    "fanvue",
    "promo",
    "archive",
    "backup_ig"
)

CONTENT_STATUS = (
    "unused",
    "edited",
    "scheduled",
    "posted",
    "archived",
    "repost_ready"
)
AI_SHOT_PRESETS = ("close portrait", "medium portrait", "full body", "environmental", "detail shot")
AI_LIGHTING_PRESETS = ("soft window", "cinematic contrast", "neon rim", "golden hour", "studio softbox")
AI_CAMERA_PRESETS = ("35mm portrait", "50mm editorial", "85mm compression", "wide establishing", "handheld motion")
THEME_MODES = ("light", "royal_blue")
PROFILE_FOLDER = "profile"
PROFILE_AVATAR_FILE = "avatar.jpg"
PROFILE_BANNER_FILE = "banner.jpg"
PROFILE_IDENTITY_FILE = "identity.json"
IDENTITY_RESERVED_KEYS = {
    "name",
    "display_name",
    "bio",
    "niche",
    "tone",
    "platform_focus",
    "status_line",
    "status",
    "accent_color",
}

app = FastAPI(title="AI Influencer OS Dashboard")

app.include_router(assets_router)
app.include_router(recent_assets_router)
app.include_router(generate_router)
app.include_router(tasks_router)

app.mount("/incoming_downloads", StaticFiles(directory="incoming_downloads"), name="incoming_downloads")

BASE_DIR = Path(__file__).resolve().parent.parent

app.include_router(storyboard_router)
app.include_router(classifier_router)
app.include_router(auto_classifier_router)
app.include_router(queue_router)
app.include_router(repost_router)
app.include_router(fanvue_router)
app.include_router(report_router)
app.include_router(stats_router)
# app.include_router(live_queue_router)
app.include_router(filter_router)
app.include_router(approve_router)
app.include_router(approved_router)
app.include_router(scheduler_router)
app.include_router(scheduled_router)
app.include_router(publisher_router)
app.include_router(published_router)
app.include_router(repost_router)
app.include_router(repost_ready_router)
app.include_router(recycle_router)
app.include_router(overview_router)
app.include_router(prompts_router)
app.include_router(execution_router)

GIANNA_MEMORY_PATH = BASE_DIR / "assets_master" / "Gianna"

def read_text_file(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read()
    except:
        return ""

def load_gianna_memory():
    memory = {}

    files_to_load = {
        "identity": GIANNA_MEMORY_PATH / "prompts" / "master_prompt.txt",
        "personality": GIANNA_MEMORY_PATH / "personality" / "personality_profile.txt",
        "storyline": GIANNA_MEMORY_PATH / "storylines" / "main_storyline.txt",
        "categories": GIANNA_MEMORY_PATH / "personality" / "content_categories.txt",
        "captions": GIANNA_MEMORY_PATH / "captions_v2" / "caption_styles.txt",
        "reels": GIANNA_MEMORY_PATH / "reels_v2" / "reel_strategy.txt"
    }

    for key, path in files_to_load.items():
        memory[key] = read_text_file(path)

    return memory

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=DASHBOARD_DIR / "static"), name="static")

app.mount(
    "/incoming_downloads",
    StaticFiles(directory=ROOT / "incoming_downloads"),
    name="incoming_downloads"
)

app.mount(
    "/media",
    StaticFiles(directory=ROOT),
    name="media"
)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    influencer: str | None = None
    category: str = Field(default="workflow", max_length=60)
    due_date: date | None = None
    notes: str = Field(default="", max_length=600)


class DailyTaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    day: date | None = None
    influencer: str | None = None
    category: str = Field(default="daily", max_length=60)
    priority: Literal["low", "normal", "high"] = "normal"
    notes: str = Field(default="", max_length=600)


class DailyTaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    day: date | None = None
    influencer: str | None = None
    category: str | None = Field(default=None, max_length=60)
    priority: Literal["low", "normal", "high"] | None = None
    notes: str | None = Field(default=None, max_length=600)
    status: Literal["open", "done", "skipped"] | None = None


class MetadataCreate(BaseModel):
    path: str = Field(min_length=1, max_length=500)
    influencer: str | None = None
    asset_type: str | None = Field(default=None, max_length=60)
    status: Literal["inbox", "review", "editing", "ready", "archived", "posted_manual"] = "inbox"
    tags: list[str] = Field(default_factory=list)
    notes: str = Field(default="", max_length=1000)
    source_prompt: str = Field(default="", max_length=1200)
    project: str = Field(default="", max_length=120)


class MetadataUpdate(BaseModel):
    influencer: str | None = None
    asset_type: str | None = Field(default=None, max_length=60)
    status: Literal["inbox", "review", "editing", "ready", "archived", "posted_manual"] | None = None
    tags: list[str] | None = None
    notes: str | None = Field(default=None, max_length=1000)
    source_prompt: str | None = Field(default=None, max_length=1200)
    project: str | None = Field(default=None, max_length=120)


class PromptCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    category: str = Field(default="general", max_length=80)
    folder: str = Field(default="general", max_length=80)
    tags: list[str] = Field(default_factory=list)
    prompt_text: str = Field(min_length=1, max_length=8000)
    notes: str = Field(default="", max_length=1200)
    quality_rating: int = Field(default=3, ge=1, le=5)
    favorite: bool = False


class PromptUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    category: str | None = Field(default=None, max_length=80)
    folder: str | None = Field(default=None, max_length=80)
    tags: list[str] | None = None
    prompt_text: str | None = Field(default=None, min_length=1, max_length=8000)
    notes: str | None = Field(default=None, max_length=1200)
    quality_rating: int | None = Field(default=None, ge=1, le=5)
    favorite: bool | None = None


class AssetLinkUpdate(BaseModel):
    path: str = Field(min_length=1, max_length=500)
    prompt_id: str = Field(default="", max_length=80)
    linked_prompt_id: str = Field(default="", max_length=80)
    influencer: str = Field(default="", max_length=80)
    generation_model: str = Field(default="", max_length=120)
    tags: list[str] = Field(default_factory=list)
    notes: str = Field(default="", max_length=1200)
    status: Literal["raw", "selected", "edited", "exported", "posted", "archived", "draft", "approved"] = DEFAULT_GENERATION_STATUS
    favorite: bool = False
    export_platforms: list[str] = Field(default_factory=list)


class AssetBulkUpdate(BaseModel):
    paths: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    status: Literal["raw", "selected", "edited", "exported", "posted", "archived"] | None = None
    influencer: str = Field(default="", max_length=80)
    favorite: bool | None = None
    export_platforms: list[str] = Field(default_factory=list)
    target_folder: str = Field(default="", max_length=80)


class AssetPathAction(BaseModel):
    path: str = Field(min_length=1, max_length=500)


class IdentityUpdate(BaseModel):
    display_name: str = Field(default="", max_length=120)
    bio: str = Field(default="", max_length=800)
    niche: str = Field(default="", max_length=160)
    tone: str = Field(default="", max_length=160)
    platform_focus: str = Field(default="", max_length=200)
    accent_color: str = Field(default="", max_length=20)
    status_line: str = Field(default="", max_length=200)


class WorkflowTaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    stage: Literal["idea", "ideas", "prompting", "generating", "reviewing", "review", "editing", "scheduled", "posting", "published", "posted", "archived", "ideation"] = "idea"
    notes: str = Field(default="", max_length=800)
    platform: str = Field(default="", max_length=80)
    due_date: date | None = None
    asset_path: str = Field(default="", max_length=500)
    prompt_id: str = Field(default="", max_length=80)
    calendar_id: str = Field(default="", max_length=80)
    priority: Literal["low", "normal", "high", "urgent"] = "normal"
    progress: int = Field(default=0, ge=0, le=100)
    tags: list[str] = Field(default_factory=list)
    checklist: list[Any] = Field(default_factory=list)


class WorkflowTaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=180)
    stage: Literal["idea", "ideas", "prompting", "generating", "reviewing", "review", "editing", "scheduled", "posting", "published", "posted", "archived", "ideation"] | None = None
    notes: str | None = Field(default=None, max_length=800)
    platform: str | None = Field(default=None, max_length=80)
    due_date: date | None = None
    asset_path: str | None = Field(default=None, max_length=500)
    prompt_id: str | None = Field(default=None, max_length=80)
    calendar_id: str | None = Field(default=None, max_length=80)
    priority: Literal["low", "normal", "high", "urgent"] | None = None
    progress: int | None = Field(default=None, ge=0, le=100)
    tags: list[str] | None = None
    checklist: list[Any] | None = None


class CalendarEntryCreate(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    scheduled_date: date
    platform: Literal["Instagram", "Fanvue", "TikTok", "X"] = "Instagram"
    asset_path: str = Field(default="", max_length=500)
    prompt_id: str = Field(default="", max_length=80)
    content_type: str = Field(default="", max_length=80)
    notes: str = Field(default="", max_length=800)
    status: Literal["idea", "planned", "generating", "editing", "ready", "published", "archived", "draft", "posted"] = "planned"
    tags: list[str] = Field(default_factory=list)
    checklist: list[Any] = Field(default_factory=list)
    priority: Literal["low", "normal", "high", "urgent"] = "normal"


class CalendarEntryUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=180)
    scheduled_date: date | None = None
    platform: Literal["Instagram", "Fanvue", "TikTok", "X"] | None = None
    asset_path: str | None = Field(default=None, max_length=500)
    prompt_id: str | None = Field(default=None, max_length=80)
    content_type: str | None = Field(default=None, max_length=80)
    notes: str | None = Field(default=None, max_length=800)
    status: Literal["idea", "planned", "generating", "editing", "ready", "published", "archived", "draft", "posted"] | None = None
    tags: list[str] | None = None
    checklist: list[Any] | None = None
    priority: Literal["low", "normal", "high", "urgent"] | None = None


class SettingsUpdate(BaseModel):
    theme: Literal["light", "royal_blue"] = "light"
    compact_mode: bool = False
    autoscan_assets: bool = True
    backup_note: str = Field(default="", max_length=300)


class RestorePayload(BaseModel):
    files: dict[str, Any] = Field(default_factory=dict)


class ExportRecordCreate(BaseModel):
    asset_path: str = Field(default="", max_length=500)
    asset_paths: list[str] = Field(default_factory=list)
    prompt_id: str = Field(default="", max_length=80)
    destination_platform: Literal["Instagram", "Fanvue", "TikTok", "X", "Archive"] = "Instagram"
    preset: Literal["Instagram", "Fanvue", "TikTok", "Archive"] = "Instagram"
    scheduled_date: date | None = None
    status: Literal["queued", "preparing", "ready", "scheduled", "exported", "history"] = "scheduled"
    notes: str = Field(default="", max_length=1200)


class ExportRecordUpdate(BaseModel):
    asset_path: str | None = Field(default=None, max_length=500)
    asset_paths: list[str] | None = None
    prompt_id: str | None = Field(default=None, max_length=80)
    destination_platform: Literal["Instagram", "Fanvue", "TikTok", "X", "Archive"] | None = None
    preset: Literal["Instagram", "Fanvue", "TikTok", "Archive"] | None = None
    scheduled_date: date | None = None
    status: Literal["queued", "preparing", "ready", "scheduled", "exported", "history"] | None = None
    notes: str | None = Field(default=None, max_length=1200)


class ProductionCalendarCreate(CalendarEntryCreate):
    influencer: str = "Gianna"


class ProductionWorkflowCreate(WorkflowTaskCreate):
    influencer: str = "Gianna"


class ProductionExportPackCreate(BaseModel):
    influencer: str = "Gianna"
    platform: Literal["Instagram", "Fanvue", "TikTok", "X", "Archive"] = "Instagram"
    preset: Literal["Instagram", "Fanvue", "TikTok", "Archive"] = "Instagram"
    asset_paths: list[str] = Field(default_factory=list)
    prompt_id: str = Field(default="", max_length=80)
    scheduled_date: date | None = None
    title: str = Field(default="", max_length=180)
    notes: str = Field(default="", max_length=1200)


class AIModelUpdate(BaseModel):
    enabled: bool | None = None
    preferred: bool | None = None
    connection_state: Literal["online", "offline"] | None = None
    vram_usage: int | None = Field(default=None, ge=0, le=100)
    queue_load: int | None = Field(default=None, ge=0, le=999)
    priority: int | None = Field(default=None, ge=1, le=99)
    tags: list[str] | None = None


class AIModelReorder(BaseModel):
    model_ids: list[str] = Field(default_factory=list)


class AIPromptActionPayload(BaseModel):
    action: Literal["generate_variations", "expand_prompt", "clean_prompt", "convert_to_cinematic"]
    influencer: str = "Gianna"
    prompt: str = Field(default="", max_length=8000)
    negative_prompt: str = Field(default="", max_length=2400)
    style_preset: str = Field(default="cinematic", max_length=80)
    shot_preset: str = Field(default="close portrait", max_length=80)
    lighting_preset: str = Field(default="cinematic contrast", max_length=80)
    camera_preset: str = Field(default="50mm editorial", max_length=80)
    blocks: list[str] = Field(default_factory=list)


class AITemplateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    influencer: str = "Gianna"
    prompt: str = Field(default="", max_length=8000)
    negative_prompt: str = Field(default="", max_length=2400)
    style_preset: str = Field(default="cinematic", max_length=80)
    shot_preset: str = Field(default="close portrait", max_length=80)
    lighting_preset: str = Field(default="cinematic contrast", max_length=80)
    camera_preset: str = Field(default="50mm editorial", max_length=80)
    blocks: list[str] = Field(default_factory=list)


class AIGenerationJobCreate(BaseModel):
    influencer: str = "Gianna"
    model_id: str = Field(default="", max_length=120)
    provider: str = Field(default="", max_length=80)
    capability: Literal["image", "video", "text", "caption", "tagging"] = "image"
    prompt_id: str = Field(default="", max_length=80)
    prompt_text: str = Field(default="", max_length=8000)
    negative_prompt: str = Field(default="", max_length=2400)
    workflow_stage: str = Field(default="prompting", max_length=80)
    priority: Literal["low", "normal", "high", "urgent"] = "normal"


class AIGenerationJobUpdate(BaseModel):
    status: Literal["queued", "running", "completed", "failed", "cancelled"] | None = None
    progress: int | None = Field(default=None, ge=0, le=100)
    eta: str | None = Field(default=None, max_length=80)
    output_asset_path: str | None = Field(default=None, max_length=500)
    error: str | None = Field(default=None, max_length=500)
    workflow_stage: str | None = Field(default=None, max_length=80)


class AIWorkflowActionPayload(BaseModel):
    action: Literal["auto_tag_asset", "suggest_caption", "suggest_hashtags", "suggest_scheduling", "generate_title", "detect_content_category"]
    influencer: str = "Gianna"
    asset_path: str = Field(default="", max_length=500)
    prompt_id: str = Field(default="", max_length=80)
    context: str = Field(default="", max_length=2400)


def read_template(name: str) -> str:
    return (DASHBOARD_DIR / "templates" / name).read_text(encoding="utf-8")


def read_json(path: Path) -> list[dict]:
    if not path.exists():
        path.write_text("[]\n", encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def auto_backup_database(reason: str = "auto") -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    marker = read_dict_json(BACKUP_MARKER_FILE)
    last_value = str(marker.get("last_backup_at", ""))
    if last_value:
        try:
            last_backup = datetime.fromisoformat(last_value)
            if (now - last_backup).total_seconds() < 1800:
                return
        except ValueError:
            pass
    backup_database(reason)
    BACKUP_MARKER_FILE.write_text(
        json.dumps({"last_backup_at": now.isoformat(timespec="seconds"), "reason": reason}, indent=2) + "\n",
        encoding="utf-8",
    )


def write_json(path: Path, rows: list[dict]) -> None:
    auto_backup_database(f"before {path.name}")
    path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


def model_values(model: BaseModel) -> dict:
    if hasattr(model, "model_dump"):
        return model.model_dump(exclude_unset=True)
    return model.dict(exclude_unset=True)


def load_tasks() -> list[dict]:
    return read_json(TASKS_FILE)


def save_tasks(tasks: list[dict]) -> None:
    write_json(TASKS_FILE, tasks)


def load_metadata() -> list[dict]:
    return read_json(METADATA_FILE)


def save_metadata(records: list[dict]) -> None:
    write_json(METADATA_FILE, records)


def load_assets() -> list[dict]:
    return read_json(ASSETS_FILE)


def save_assets(records: list[dict]) -> None:
    write_json(ASSETS_FILE, records)


def load_daily_tasks() -> list[dict]:
    return read_json(DAILY_TASKS_FILE)


def save_daily_tasks(tasks: list[dict]) -> None:
    write_json(DAILY_TASKS_FILE, tasks)


def load_stored_prompts() -> list[dict]:
    return read_json(PROMPTS_FILE)


def save_stored_prompts(prompts: list[dict]) -> None:
    write_json(PROMPTS_FILE, prompts)


def load_asset_links() -> list[dict]:
    return read_json(ASSET_LINKS_FILE)


def save_asset_links(records: list[dict]) -> None:
    write_json(ASSET_LINKS_FILE, records)


def load_workflow_tasks() -> list[dict]:
    return read_json(WORKFLOW_FILE)


def save_workflow_tasks(records: list[dict]) -> None:
    write_json(WORKFLOW_FILE, records)


def load_calendar_entries() -> list[dict]:
    return read_json(CONTENT_CALENDAR_FILE)


def save_calendar_entries(records: list[dict]) -> None:
    write_json(CONTENT_CALENDAR_FILE, records)


def load_export_records() -> list[dict]:
    return read_json(EXPORTS_FILE)


def save_export_records(records: list[dict]) -> None:
    write_json(EXPORTS_FILE, records)


def load_workflow_relations() -> list[dict]:
    return read_json(WORKFLOW_RELATIONS_FILE)


def save_workflow_relations(records: list[dict]) -> None:
    write_json(WORKFLOW_RELATIONS_FILE, records)


def load_analytics_cache() -> dict:
    return read_dict_json(ANALYTICS_CACHE_FILE)


def save_analytics_cache(records: dict) -> None:
    write_dict_json(ANALYTICS_CACHE_FILE, records)


def load_ai_model_registry() -> list[dict]:
    records = read_json(AI_MODEL_REGISTRY_FILE)
    if records:
        return records
    records = default_ai_model_registry()
    save_ai_model_registry(records)
    return records


def save_ai_model_registry(records: list[dict]) -> None:
    write_json(AI_MODEL_REGISTRY_FILE, records)


def load_ai_generation_queue() -> list[dict]:
    return read_json(AI_GENERATION_QUEUE_FILE)


def save_ai_generation_queue(records: list[dict]) -> None:
    write_json(AI_GENERATION_QUEUE_FILE, records)


def load_ai_memory() -> dict:
    memory = read_dict_json(AI_MEMORY_FILE)
    if memory:
        return normalize_ai_memory(memory)
    memory = default_ai_memory()
    save_ai_memory(memory)
    return memory


def save_ai_memory(memory: dict) -> None:
    write_dict_json(AI_MEMORY_FILE, normalize_ai_memory(memory))


def normalize_influencer(value: str | None) -> str | None:
    if not value:
        return None
    match = value.strip().capitalize()
    if match not in INFLUENCERS:
        raise HTTPException(status_code=400, detail="Unknown influencer")
    return match


def normalize_tags(tags: list[str] | None) -> list[str]:
    if not tags:
        return []
    cleaned = []
    for tag in tags:
        value = str(tag).strip().lower()
        if value and value not in cleaned:
            cleaned.append(value[:40])
    return cleaned[:20]


def normalize_tag_input(value: str | list[str] | None) -> list[str]:
    if isinstance(value, str):
        parts = [part.strip() for part in value.split(",")]
        return normalize_tags(parts)
    return normalize_tags(value)


def normalize_export_platforms(platforms: str | list[str] | None) -> list[str]:
    if not platforms:
        return []
    if isinstance(platforms, str):
        platforms = [part.strip() for part in platforms.split(",")]
    cleaned = []
    for platform in platforms:
        value = str(platform).strip().lower()
        if value and value not in cleaned:
            cleaned.append(value[:40])
    return cleaned[:12]


def normalize_generation_status(value: object) -> str:
    status = str(value or DEFAULT_GENERATION_STATUS).strip().lower()
    status = GENERATION_STATUS_ALIASES.get(status, status)
    if status not in GENERATION_STATUSES:
        return DEFAULT_GENERATION_STATUS
    return status


def normalize_workflow_stage(value: object) -> str:
    stage = str(value or WORKFLOW_STAGES[0]).strip().lower()
    stage = WORKFLOW_STAGE_ALIASES.get(stage, stage)
    if stage not in WORKFLOW_STAGES:
        return WORKFLOW_STAGES[0]
    return stage


def normalize_calendar_status(value: object) -> str:
    status = str(value or "planned").strip().lower()
    status = CALENDAR_STATUS_ALIASES.get(status, status)
    if status not in CALENDAR_STATUSES:
        return "planned"
    return status


def normalize_priority(value: object) -> str:
    priority = str(value or "normal").strip().lower()
    if priority not in PRIORITY_LEVELS:
        return "normal"
    return priority


def normalize_checklist(value: list[Any] | None) -> list[dict]:
    if not value:
        return []
    cleaned: list[dict] = []
    for item in value[:20]:
        if isinstance(item, dict):
            text = str(item.get("text", item.get("title", ""))).strip()
            done = bool(item.get("done", item.get("completed", False)))
        else:
            text = str(item).strip()
            done = False
        if text:
            cleaned.append({"text": text[:140], "done": done})
    return cleaned


def normalize_ai_provider(value: object) -> str:
    provider = str(value or "").strip()
    for candidate in AI_PROVIDERS:
        if provider.lower() == candidate.lower():
            return candidate
    return "Local API"


def normalize_ai_capabilities(value: list[str] | str | None) -> list[str]:
    raw = value.split(",") if isinstance(value, str) else (value or [])
    capabilities: list[str] = []
    for item in raw:
        capability = str(item).strip().lower()
        if capability in AI_CAPABILITIES and capability not in capabilities:
            capabilities.append(capability)
    return capabilities or ["text"]


def normalize_ai_memory(memory: dict) -> dict:
    defaults = default_ai_memory(include_presets=False)
    normalized = {**defaults, **memory}
    presets = {**defaults["reusable_presets"], **dict(memory.get("reusable_presets", {}))}
    for key in ("style", "shot", "lighting", "camera", "blocks", "templates"):
        presets.setdefault(key, [])
    normalized["reusable_presets"] = presets
    for key in ("prompt_history", "generation_history", "model_usage", "recent_actions"):
        normalized.setdefault(key, [] if key != "model_usage" else {})
    return normalized


def default_ai_model_registry() -> list[dict]:
    now = datetime.now().isoformat(timespec="seconds")
    seeds = [
        ("ollama-text-router", "Ollama", "text", ["text", "caption", "tagging"], ["local-llm", "future-ollama"], 1),
        ("openclaw-agent-router", "OpenClaw", "agent", ["text", "caption", "tagging"], ["agent", "future-openclaw"], 2),
        ("stable-diffusion-image", "Stable Diffusion", "image", ["image"], ["image", "local"], 3),
        ("flux-image", "Flux", "image", ["image"], ["image", "premium"], 4),
        ("comfyui-pipeline", "ComfyUI", "graph", ["image", "video"], ["node-graph", "pipeline"], 5),
        ("local-api-general", "Local API", "multi", ["text", "image", "video", "caption", "tagging"], ["local-endpoint"], 6),
        ("external-api-router", "External API", "multi", ["text", "image", "video", "caption", "tagging"], ["manual-config"], 7),
    ]
    return [
        {
            "id": model_id,
            "name": provider,
            "provider": provider,
            "connection_state": "offline",
            "enabled": provider == "Local API",
            "preferred": provider == "Local API",
            "vram_usage": 0,
            "type": model_type,
            "queue_load": 0,
            "last_activity": "Not connected",
            "tags": tags,
            "capabilities": capabilities,
            "priority": priority,
            "created_at": now,
            "updated_at": now,
        }
        for model_id, provider, model_type, capabilities, tags, priority in seeds
    ]


def default_ai_memory(include_presets: bool = True) -> dict:
    presets = {
        "style": list(AI_STYLE_PRESETS),
        "shot": list(AI_SHOT_PRESETS),
        "lighting": list(AI_LIGHTING_PRESETS),
        "camera": list(AI_CAMERA_PRESETS),
        "blocks": [
            "consistent identity details",
            "premium editorial polish",
            "natural pose language",
            "clean background separation",
        ],
        "templates": [],
    } if include_presets else {
        "style": [],
        "shot": [],
        "lighting": [],
        "camera": [],
        "blocks": [],
        "templates": [],
    }
    return {
        "prompt_history": [],
        "generation_history": [],
        "model_usage": {},
        "recent_actions": [],
        "reusable_presets": presets,
    }


def preferred_ai_model(models: list[dict]) -> dict:
    enabled = [model for model in models if model.get("enabled")]
    preferred = next((model for model in enabled if model.get("preferred")), None)
    if preferred:
        return preferred
    return sorted(enabled or models, key=lambda model: int(model.get("priority", 99) or 99))[0]


def decorate_ai_model(model: dict, queue: list[dict]) -> dict:
    decorated = dict(model)
    decorated["provider"] = normalize_ai_provider(model.get("provider"))
    decorated["connection_state"] = str(model.get("connection_state", "offline")).lower()
    if decorated["connection_state"] not in AI_CONNECTION_STATES:
        decorated["connection_state"] = "offline"
    decorated["enabled"] = bool(model.get("enabled", False))
    decorated["preferred"] = bool(model.get("preferred", False))
    decorated["vram_usage"] = max(0, min(int(model.get("vram_usage", 0) or 0), 100))
    decorated["queue_load"] = sum(1 for job in queue if job.get("model_id") == model.get("id") and job.get("status") in {"queued", "running"})
    decorated["tags"] = normalize_tag_input(model.get("tags", []))
    decorated["capabilities"] = normalize_ai_capabilities(model.get("capabilities", []))
    decorated["priority"] = max(1, min(int(model.get("priority", 99) or 99), 99))
    return decorated


def ai_queue_summary(queue: list[dict]) -> dict:
    return {
        "total": len(queue),
        **{status: sum(1 for job in queue if job.get("status") == status) for status in AI_QUEUE_STATUSES},
    }


def append_ai_action(action: dict) -> None:
    memory = load_ai_memory()
    actions = memory.setdefault("recent_actions", [])
    actions.insert(0, action)
    memory["recent_actions"] = actions[:80]
    save_ai_memory(memory)


def append_prompt_history(payload: dict, response: dict) -> None:
    memory = load_ai_memory()
    history = memory.setdefault("prompt_history", [])
    history.insert(0, {
        "id": uuid4().hex,
        "action": payload.get("action", ""),
        "influencer": payload.get("influencer", ""),
        "prompt": payload.get("prompt", ""),
        "negative_prompt": payload.get("negative_prompt", ""),
        "style_preset": payload.get("style_preset", ""),
        "shot_preset": payload.get("shot_preset", ""),
        "lighting_preset": payload.get("lighting_preset", ""),
        "camera_preset": payload.get("camera_preset", ""),
        "result": response.get("result"),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    })
    memory["prompt_history"] = history[:120]
    save_ai_memory(memory)


def append_generation_history(job: dict, detail: str) -> None:
    memory = load_ai_memory()
    history = memory.setdefault("generation_history", [])
    history.insert(0, {
        "id": uuid4().hex,
        "job_id": job.get("id", ""),
        "model_id": job.get("model_id", ""),
        "provider": job.get("provider", ""),
        "status": job.get("status", ""),
        "detail": detail,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    })
    memory["generation_history"] = history[:160]
    usage = memory.setdefault("model_usage", {})
    model_id = str(job.get("model_id", "unassigned"))
    usage[model_id] = int(usage.get(model_id, 0) or 0) + 1
    save_ai_memory(memory)


def system_resource_snapshot(queue: list[dict]) -> dict:
    disk = shutil.disk_usage(ROOT)
    memory = {"total": None, "available": None, "used_percent": None}
    try:
        class MemoryStatus(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        status = MemoryStatus()
        status.dwLength = ctypes.sizeof(MemoryStatus)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):  # type: ignore[attr-defined]
            memory = {
                "total": int(status.ullTotalPhys),
                "available": int(status.ullAvailPhys),
                "used_percent": int(status.dwMemoryLoad),
            }
    except (AttributeError, OSError):
        pass
    running = sum(1 for job in queue if job.get("status") == "running")
    queued = sum(1 for job in queue if job.get("status") == "queued")
    return {
        "cpu": {
            "cores": os.cpu_count() or 1,
            "usage_percent": min(95, (running * 18) + (queued * 4)),
            "source": "local queue estimate",
        },
        "ram": memory,
        "gpu": {"name": "GPU monitor placeholder", "usage_percent": 0, "source": "future adapter"},
        "vram": {"used_percent": 0, "source": "future adapter"},
        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "used_percent": round((disk.used / disk.total) * 100, 1) if disk.total else 0,
        },
        "active_processes": [
            {"name": "FastAPI dashboard", "status": "active"},
            {"name": "AI queue simulator", "status": "standby"},
            {"name": "Provider adapters", "status": "prepared"},
        ],
        "queue_usage": ai_queue_summary(queue),
    }


def safe_relative_path(value: str) -> Path:
    candidate = Path(value.strip().replace("/", "\\"))
    if candidate.is_absolute():
        try:
            candidate = candidate.resolve().relative_to(ROOT)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Path must stay inside the OS folder") from exc
    if ".." in candidate.parts:
        raise HTTPException(status_code=400, detail="Path cannot include parent traversal")
    full_path = (ROOT / candidate).resolve()
    try:
        full_path.relative_to(ROOT)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Path must stay inside the OS folder") from exc
    return candidate


def safe_folder_shortcut(folder_key: str) -> Path:
    folder = FOLDER_SHORTCUTS.get(folder_key)
    if folder is None:
        raise HTTPException(status_code=404, detail="Folder shortcut not found")
    resolved = folder.resolve()
    try:
        resolved.relative_to(ROOT)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Folder shortcut must stay inside the OS folder") from exc
    if not resolved.exists() or not resolved.is_dir():
        raise HTTPException(status_code=404, detail="Folder does not exist")
    return resolved


def safe_asset_file(relative_path_value: str, influencer: str | None = None) -> Path:
    relative_path = safe_relative_path(relative_path_value)
    full_path = (ROOT / relative_path).resolve()
    if influencer and not str(relative_path).lower().startswith(influencer.lower() + "\\"):
        raise HTTPException(status_code=400, detail="Asset must stay inside the influencer folder")
    if not full_path.exists() or not full_path.is_file():
        raise HTTPException(status_code=404, detail="Asset file not found")
    if full_path.suffix.lower() not in ASSET_BROWSER_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported asset preview type")
    return full_path


def safe_workspace_asset_file(relative_path_value: str, influencer: str) -> Path:
    relative_path = safe_relative_path(relative_path_value)
    if not relative_path.parts:
        raise HTTPException(status_code=400, detail="Asset path is required")
    first = relative_path.parts[0].lower()
    allowed_roots = {influencer.lower(), *GLOBAL_ASSET_BROWSER_FOLDERS}
    if first not in allowed_roots:
        raise HTTPException(status_code=400, detail="Asset must stay inside this workspace or a tracked media folder")
    full_path = (ROOT / relative_path).resolve()
    if not full_path.exists() or not full_path.is_file():
        raise HTTPException(status_code=404, detail="Asset file not found")
    if full_path.suffix.lower() not in ASSET_BROWSER_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported asset preview type")
    return full_path


def read_dict_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def write_dict_json(path: Path, value: dict) -> None:
    auto_backup_database(f"before {path.name}")
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def load_settings() -> dict:
    settings = read_dict_json(SETTINGS_FILE)
    return {
        "theme": settings.get("theme", "light") if settings.get("theme", "light") in THEME_MODES else "light",
        "compact_mode": bool(settings.get("compact_mode", False)),
        "autoscan_assets": bool(settings.get("autoscan_assets", True)),
        "backup_note": str(settings.get("backup_note", "")),
        "updated_at": settings.get("updated_at", ""),
    }


def save_settings(settings: dict) -> None:
    write_dict_json(SETTINGS_FILE, settings)


def database_files() -> dict[str, Path]:
    return {
        "asset_links.json": ASSET_LINKS_FILE,
        "asset_metadata.json": METADATA_FILE,
        "assets.json": ASSETS_FILE,
        "content_calendar.json": CONTENT_CALENDAR_FILE,
        "creator_settings.json": SETTINGS_FILE,
        "daily_tasks.json": DAILY_TASKS_FILE,
        "dashboard_tasks.json": TASKS_FILE,
        "export_records.json": EXPORTS_FILE,
        "workflow_relations.json": WORKFLOW_RELATIONS_FILE,
        "analytics_cache.json": ANALYTICS_CACHE_FILE,
        "ai_model_registry.json": AI_MODEL_REGISTRY_FILE,
        "ai_generation_queue.json": AI_GENERATION_QUEUE_FILE,
        "ai_memory.json": AI_MEMORY_FILE,
        "prompts.json": PROMPTS_FILE,
        "workflow_boards.json": WORKFLOW_FILE,
    }


def backup_database(reason: str = "manual") -> dict:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = BACKUP_DIR / stamp
    target.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for filename, path in database_files().items():
        if not path.exists():
            continue
        shutil.copy2(path, target / filename)
        copied.append(filename)
    manifest = {
        "id": stamp,
        "reason": reason,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "files": copied,
    }
    (target / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def list_backup_snapshots() -> list[dict]:
    if not BACKUP_DIR.exists():
        return []
    snapshots = []
    for item in BACKUP_DIR.iterdir():
        if not item.is_dir():
            continue
        files = sorted(path.name for path in item.glob("*.json"))
        snapshots.append({
            "backup_id": item.name,
            "path": str(item),
            "files": files,
            "created_at": datetime.fromtimestamp(item.stat().st_ctime).isoformat(timespec="seconds"),
        })
    snapshots.sort(key=lambda record: record["backup_id"], reverse=True)
    return snapshots


def restore_backup_snapshot(backup_id: str) -> dict:
    safe_id = Path(backup_id).name
    backup_dir = BACKUP_DIR / safe_id
    if not backup_dir.exists() or not backup_dir.is_dir():
        raise HTTPException(status_code=404, detail="Backup snapshot not found")
    pre_restore = backup_database("pre-backup-restore")
    restored: list[str] = []
    known_files = database_files()
    for filename, target_path in known_files.items():
        source = backup_dir / filename
        if not source.exists() or not source.is_file():
            continue
        value = json.loads(source.read_text(encoding="utf-8"))
        if isinstance(value, list):
            write_json(target_path, value)
        elif isinstance(value, dict):
            write_dict_json(target_path, value)
        restored.append(filename)
    return {"restored": restored, "backup": safe_id, "pre_restore_backup": pre_restore}


def status_item(label: str, status: str, detail: str, value: int | str | None = None) -> dict:
    return {
        "label": label,
        "status": status,
        "detail": detail,
        "value": value,
    }


def watcher_status() -> dict:
    watcher_script = ROOT / "scripts" / "watcher.py"
    heartbeat = read_dict_json(WATCHER_HEARTBEAT_FILE)
    last_seen = heartbeat.get("last_seen")
    if last_seen:
        try:
            last_seen_at = datetime.fromisoformat(last_seen)
        except ValueError:
            last_seen_at = None
        if last_seen_at:
            age_seconds = (datetime.now() - last_seen_at).total_seconds()
            if age_seconds < 90:
                return status_item("Watcher", "online", f"Heartbeat {int(age_seconds)}s ago", "Active")
            return status_item("Watcher", "idle", f"Last heartbeat {int(age_seconds // 60)}m ago", "Idle")
    if watcher_script.exists():
        return status_item("Watcher", "offline", "Watcher script is installed, no active heartbeat", "Inactive")
    return status_item("Watcher", "offline", "Watcher script not found", "Missing")


def ollama_status() -> dict:
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=0.7) as response:
            if response.status == 200:
                return status_item("Ollama", "online", "Local model server responded", "Online")
    except (OSError, urllib.error.URLError, TimeoutError):
        pass
    return status_item("Ollama", "offline", "No response on 127.0.0.1:11434", "Offline")


def api_status() -> dict:
    try:
        socket.create_connection(("127.0.0.1", 8002), timeout=0.4).close()
    except OSError:
        return status_item("API", "offline", "Dashboard API port unavailable", "Offline")
    return status_item("API", "online", "FastAPI dashboard is responding", "Online")


def file_snapshot(relative_path: Path) -> dict:
    full_path = ROOT / relative_path
    if not full_path.exists() or not full_path.is_file():
        return {"file_exists": False, "file_size": 0, "file_modified": None}
    stat = full_path.stat()
    return {
        "file_exists": True,
        "file_size": stat.st_size,
        "file_modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
    }


def asset_file_type(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in IMAGE_EXTENSIONS:
        return "image"
    if suffix in VIDEO_EXTENSIONS:
        return "video"
    return "asset"


def asset_links_by_path() -> dict[str, dict]:
    return {record.get("path", ""): record for record in load_asset_links()}


def export_history_by_path(name: str) -> dict[str, list[dict]]:
    prompts = prompt_lookup(name)
    history: dict[str, list[dict]] = {}
    for record in load_export_records():
        if record.get("influencer") != name:
            continue
        paths = normalize_asset_paths(record.get("asset_paths", []), record.get("asset_path", ""))
        for asset_path in paths:
            history.setdefault(asset_path, []).append(decorate_export_record(record, name, prompts))
    for records in history.values():
        records.sort(key=lambda item: item.get("updated_at", item.get("created_at", "")), reverse=True)
    return history


def workflow_items_by_path(name: str) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for record in load_workflow_tasks():
        if record.get("influencer") != name:
            continue
        asset_path = str(record.get("asset_path", "")).strip()
        if not asset_path:
            continue
        item = {
            "id": record.get("id", ""),
            "title": record.get("title", "Workflow Item"),
            "stage": normalize_workflow_stage(record.get("stage")),
            "progress": int(record.get("progress", 0) or 0),
            "calendar_id": record.get("calendar_id", ""),
        }
        grouped.setdefault(asset_path, []).append(item)
    return grouped


def calendar_items_by_path(name: str) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    prompts = prompt_lookup(name)
    for record in load_calendar_entries():
        if record.get("influencer") != name:
            continue
        asset_path = str(record.get("asset_path", "")).strip()
        if not asset_path:
            continue
        item = decorate_calendar_entry(record, name, prompts)
        grouped.setdefault(asset_path, []).append(item)
    return grouped


def prompt_preview(text: str, limit: int = 220) -> str:
    clean = " ".join(str(text or "").split())
    if len(clean) <= limit:
        return clean
    return clean[:limit].rstrip() + "..."


def prompt_lookup(name: str) -> dict[str, dict]:
    return {record["id"]: record for record in influencer_prompt_records(name)}


def linked_prompt_summary(prompt_id: str, prompts: dict[str, dict]) -> dict | None:
    prompt = prompts.get(prompt_id)
    if not prompt:
        return None
    return {
        "id": prompt["id"],
        "title": prompt.get("title", "Untitled Prompt"),
        "category": prompt.get("category", "general"),
        "quality_rating": prompt.get("quality_rating", 0),
        "preview": prompt_preview(prompt.get("prompt_text", "")),
    }


def linked_assets_for_prompts(name: str) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for record in load_asset_links():
        if record.get("influencer") != name:
            continue
        prompt_id = str(record.get("prompt_id") or record.get("linked_prompt_id") or "").strip()
        if not prompt_id:
            continue
        grouped.setdefault(prompt_id, []).append({
            "path": record.get("path", ""),
            "filename": record.get("filename", Path(str(record.get("path", "asset"))).name),
            "status": normalize_generation_status(record.get("status")),
            "favorite": bool(record.get("favorite", False)),
        })
    for assets in grouped.values():
        assets.sort(key=lambda item: item.get("filename", ""))
    return grouped


def asset_preview_url(relative_path: Path) -> str | None:
    if relative_path.suffix.lower() not in ASSET_BROWSER_EXTENSIONS:
        return None
    return "/media/" + str(relative_path).replace("\\", "/")


def image_dimensions(path: Path) -> dict:
    extension = path.suffix.lower()
    try:
        with path.open("rb") as handle:
            header = handle.read(32)
            if extension == ".png" and header.startswith(b"\x89PNG\r\n\x1a\n"):
                return {"width": int.from_bytes(header[16:20], "big"), "height": int.from_bytes(header[20:24], "big")}
            if extension in {".jpg", ".jpeg"} and header.startswith(b"\xff\xd8"):
                handle.seek(2)
                while True:
                    marker_start = handle.read(1)
                    if not marker_start:
                        break
                    if marker_start != b"\xff":
                        continue
                    marker = handle.read(1)
                    while marker == b"\xff":
                        marker = handle.read(1)
                    if marker in {b"\xc0", b"\xc1", b"\xc2", b"\xc3", b"\xc5", b"\xc6", b"\xc7", b"\xc9", b"\xca", b"\xcb", b"\xcd", b"\xce", b"\xcf"}:
                        length = int.from_bytes(handle.read(2), "big")
                        data = handle.read(length - 2)
                        return {"width": int.from_bytes(data[3:5], "big"), "height": int.from_bytes(data[1:3], "big")}
                    length_bytes = handle.read(2)
                    if len(length_bytes) != 2:
                        break
                    handle.seek(max(int.from_bytes(length_bytes, "big") - 2, 0), 1)
            if extension == ".gif" and header.startswith((b"GIF87a", b"GIF89a")):
                return {"width": int.from_bytes(header[6:8], "little"), "height": int.from_bytes(header[8:10], "little")}
            if extension == ".webp" and header.startswith(b"RIFF") and header[8:12] == b"WEBP":
                if header[12:16] == b"VP8X":
                    return {"width": int.from_bytes(header[24:27], "little") + 1, "height": int.from_bytes(header[27:30], "little") + 1}
    except OSError:
        pass
    return {"width": None, "height": None}


def asset_suggested_tags(path: Path, file_type: str, asset_group: str, link: dict, prompt: dict | None) -> list[str]:
    candidates = [file_type, asset_group]
    filename = path.stem.lower().replace("_", " ").replace("-", " ")
    for token in ("raw", "edited", "export", "reel", "reference", "portrait", "video", "image"):
        if token in filename:
            candidates.append(token)
    if link.get("status"):
        candidates.append(normalize_generation_status(link.get("status")))
    if prompt:
        candidates.append(str(prompt.get("category") or "prompt"))
    seen: set[str] = set()
    tags = []
    for candidate in candidates:
        cleaned = str(candidate or "").strip().lower()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            tags.append(cleaned)
    return tags[:8]


def influencer_initials(name: str) -> str:
    parts = [part for part in name.replace("_", " ").replace("-", " ").split() if part]
    if not parts:
        return "OS"
    return "".join(part[0].upper() for part in parts[:2])


def normalize_hex_color(value: object) -> str:
    text = str(value or "").strip()
    if not text.startswith("#"):
        return ""
    raw = text[1:]
    if len(raw) == 3:
        raw = "".join(character * 2 for character in raw)
    if len(raw) != 6 or any(character not in "0123456789abcdefABCDEF" for character in raw):
        return ""
    return f"#{raw.lower()}"


def hex_to_rgb_text(value: str) -> str:
    color = normalize_hex_color(value)
    if not color:
        return ""
    return ", ".join(str(int(color[index:index + 2], 16)) for index in (1, 3, 5))


def profile_media_url(name: str, filename: str) -> str | None:
    path = ROOT / name.lower() / PROFILE_FOLDER / filename
    if not path.exists() or not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS:
        return None
    return asset_preview_url(path.relative_to(ROOT))


def identity_value(value: object) -> str:
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=True)
    return str(value)


def influencer_identity(name: str) -> dict:
    profile_folder = ROOT / name.lower() / PROFILE_FOLDER
    identity_file = profile_folder / PROFILE_IDENTITY_FILE
    metadata = read_dict_json(identity_file)
    accent_color = normalize_hex_color(metadata.get("accent_color"))
    display_name = str(metadata.get("display_name") or metadata.get("name") or name).strip() or name
    identity_metadata = {
        key: identity_value(value)
        for key, value in metadata.items()
        if key not in IDENTITY_RESERVED_KEYS and value not in ("", None, [], {})
    }
    return {
        "display_name": display_name,
        "initials": influencer_initials(display_name),
        "bio": str(metadata.get("bio") or "").strip(),
        "niche": str(metadata.get("niche") or "").strip(),
        "tone": str(metadata.get("tone") or "").strip(),
        "platform_focus": str(metadata.get("platform_focus") or "").strip(),
        "status_line": str(metadata.get("status_line") or metadata.get("status") or "").strip(),
        "accent_color": accent_color,
        "accent_rgb": hex_to_rgb_text(accent_color),
        "avatar_url": profile_media_url(name, PROFILE_AVATAR_FILE),
        "banner_url": profile_media_url(name, PROFILE_BANNER_FILE),
        "profile_folder": str(profile_folder),
        "profile_folder_exists": profile_folder.exists(),
        "identity_json_exists": identity_file.exists(),
        "metadata": identity_metadata,
    }


def save_influencer_identity(name: str, payload: IdentityUpdate) -> dict:
    profile_folder = ROOT / name.lower() / PROFILE_FOLDER
    profile_folder.mkdir(parents=True, exist_ok=True)
    current = read_dict_json(profile_folder / PROFILE_IDENTITY_FILE)
    accent_color = normalize_hex_color(payload.accent_color)
    current.update({
        "display_name": payload.display_name.strip() or name,
        "bio": payload.bio.strip(),
        "niche": payload.niche.strip(),
        "tone": payload.tone.strip(),
        "platform_focus": payload.platform_focus.strip(),
        "accent_color": accent_color,
        "status_line": payload.status_line.strip(),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    })
    write_dict_json(profile_folder / PROFILE_IDENTITY_FILE, current)
    return influencer_identity(name)


def backup_existing_file(path: Path) -> None:
    if not path.exists() or not path.is_file():
        return
    backup_name = f"{path.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{path.suffix}"
    shutil.copy2(path, path.with_name(backup_name))


def sanitize_filename(filename: str) -> str:
    name = Path(filename or "upload").name.replace("\\", "_").replace("/", "_").strip()
    keep = []
    for character in name:
        if character.isalnum() or character in {".", "-", "_", " "}:
            keep.append(character)
    cleaned = "".join(keep).strip().replace(" ", "_")
    return cleaned or f"upload_{uuid4().hex[:8]}"


def unique_path(folder: Path, filename: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    candidate = folder / sanitize_filename(filename)
    if not candidate.exists():
        return candidate
    stem = candidate.stem
    suffix = candidate.suffix
    return folder / f"{stem}_{uuid4().hex[:8]}{suffix}"


def save_profile_upload(name: str, content: bytes, source_filename: str, target_filename: str) -> dict:
    source_name = sanitize_filename(source_filename or target_filename)
    extension = Path(source_name).suffix.lower()
    if extension not in IMAGE_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Profile images must be jpg, jpeg, png, webp, or gif")
    profile_folder = ROOT / name.lower() / PROFILE_FOLDER
    profile_folder.mkdir(parents=True, exist_ok=True)
    target = profile_folder / target_filename
    backup_existing_file(target)
    target.write_bytes(content)
    return influencer_identity(name)


def save_asset_upload(name: str, content: bytes, source_filename: str, folder: str) -> dict:
    target_folder_name = folder.strip().lower() if folder else "images"
    if target_folder_name not in ASSET_UPLOAD_FOLDERS:
        raise HTTPException(status_code=400, detail="Unsupported asset folder")
    source_name = sanitize_filename(source_filename or "asset")
    extension = Path(source_name).suffix.lower()
    if extension not in ASSET_BROWSER_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Asset uploads must be image or video files")
    target_folder = ROOT / name.lower() / target_folder_name
    target = unique_path(target_folder, source_name)
    target.write_bytes(content)
    now = datetime.now().isoformat(timespec="seconds")
    path_key = str(target.relative_to(ROOT))
    records = load_asset_links()
    if not any(record.get("path") == path_key for record in records):
        records.append({
            "id": uuid4().hex,
            "schema_version": 1,
            "influencer": name,
            "path": path_key,
            "filename": target.name,
            "file_extension": target.suffix.lower(),
            "file_type": asset_file_type(target),
            "prompt_id": "",
            "linked_prompt_id": "",
            "generation_model": "",
            "tags": [],
            "notes": "",
            "status": DEFAULT_GENERATION_STATUS,
            "favorite": False,
            "export_platforms": [],
            "created_at": now,
            "updated_at": now,
            "status_changed_at": now,
        })
        save_asset_links(records)
    scan_asset_log()
    stat = target.stat()
    file_type = asset_file_type(target)
    return {
        "filename": target.name,
        "path": str(target.relative_to(ROOT)),
        "folder": target_folder_name,
        "extension": target.suffix.lower(),
        "file_type": file_type,
        "file_size": stat.st_size,
        "dimensions": image_dimensions(target) if file_type == "image" else {"width": None, "height": None},
        "influencer": name,
        "created_at": now,
        "modified_date": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
    }


def move_asset_with_links(
    asset_path: Path,
    name: str,
    target_folder_name: str,
    records: list[dict],
) -> tuple[Path, str, str]:
    if not target_folder_name:
        return asset_path, str(asset_path.relative_to(ROOT)), str(asset_path.relative_to(ROOT))
    if target_folder_name not in ASSET_UPLOAD_FOLDERS:
        raise HTTPException(status_code=400, detail="Unsupported target folder")
    old_key = str(asset_path.relative_to(ROOT))
    current_parts = asset_path.relative_to(ROOT).parts
    if len(current_parts) > 1 and current_parts[1].lower() == target_folder_name:
        return asset_path, old_key, old_key
    target_path = unique_path(ROOT / name.lower() / target_folder_name, asset_path.name)
    shutil.move(str(asset_path), str(target_path))
    new_key = str(target_path.relative_to(ROOT))
    for record in records:
        if record.get("path") == old_key:
            record["path"] = new_key
            record["filename"] = target_path.name
            record["file_extension"] = target_path.suffix.lower()
            record["file_type"] = asset_file_type(target_path)
            record["updated_at"] = datetime.now().isoformat(timespec="seconds")
    export_records = load_export_records()
    updated_exports = False
    for export_record in export_records:
        if export_record.get("asset_path") == old_key:
            export_record["asset_path"] = new_key
            export_record["updated_at"] = datetime.now().isoformat(timespec="seconds")
            updated_exports = True
    if updated_exports:
        save_export_records(export_records)
    return target_path, old_key, new_key


def merge_asset_tags(current: list[str], incoming: list[str]) -> list[str]:
    seen: set[str] = set()
    merged: list[str] = []
    for tag in [*current, *incoming]:
        cleaned = str(tag or "").strip()
        key = cleaned.lower()
        if cleaned and key not in seen:
            seen.add(key)
            merged.append(cleaned)
    return merged


def asset_record(
    path: Path,
    links: dict[str, dict],
    prompts: dict[str, dict],
    exports: dict[str, list[dict]] | None = None,
    workflow: dict[str, list[dict]] | None = None,
    calendar: dict[str, list[dict]] | None = None,
) -> dict:
    relative_path = path.relative_to(ROOT)
    path_key = str(relative_path)
    if relative_path.parts and relative_path.parts[0].lower() in {name.lower() for name in INFLUENCERS}:
        asset_group = relative_path.parts[1] if len(relative_path.parts) > 1 else "assets"
    else:
        asset_group = relative_path.parts[0] if relative_path.parts else "assets"
    stat = path.stat()
    file_type = asset_file_type(path)
    link = links.get(path_key, {})
    prompt_id = str(link.get("prompt_id") or link.get("linked_prompt_id") or "").strip()
    status = normalize_generation_status(link.get("status"))
    prompt = linked_prompt_summary(prompt_id, prompts)
    return {
        "id": path_key.replace("\\", "/"),
        "path": path_key,
        "filename": path.name,
        "extension": path.suffix.lower(),
        "file_type": file_type,
        "asset_group": asset_group,
        "dimensions": image_dimensions(path) if file_type == "image" else {"width": None, "height": None},
        "duration": None,
        "created_date": datetime.fromtimestamp(stat.st_ctime).isoformat(timespec="seconds"),
        "modified_date": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
        "file_size": stat.st_size,
        "preview_url": asset_preview_url(relative_path),
        "metadata": {
            "prompt_id": prompt_id,
            "linked_prompt_id": prompt_id,
            "influencer": str(link.get("influencer", "")),
            "generation_model": str(link.get("generation_model", "")),
            "tags": normalize_tag_input(link.get("tags", [])),
            "notes": str(link.get("notes", "")),
            "status": status,
            "favorite": bool(link.get("favorite", False)),
            "export_platforms": normalize_export_platforms(link.get("export_platforms", [])),
            "created_at": str(link.get("created_at", "")),
            "updated_at": str(link.get("updated_at", "")),
        },
        "suggested_tags": asset_suggested_tags(path, file_type, asset_group, link, prompt),
        "prompt": prompt,
        "export_history": (exports or {}).get(path_key, []),
        "workflow_items": (workflow or {}).get(path_key, []),
        "calendar_slots": (calendar or {}).get(path_key, []),
    }


def influencer_asset_files(name: str) -> list[Path]:
    roots = [ROOT / name.lower(), *(ROOT / folder for folder in GLOBAL_ASSET_BROWSER_FOLDERS)]
    seen: set[Path] = set()
    files: list[Path] = []
    for base in roots:
        if not base.exists():
            continue
        for item in base.rglob("*"):
            if not item.is_file() or item.suffix.lower() not in ASSET_BROWSER_EXTENSIONS:
                continue
            if base.name == name.lower() and PROFILE_FOLDER in item.relative_to(base).parts:
                continue
            resolved = item.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            files.append(item)
    files.sort(key=lambda item: item.stat().st_mtime, reverse=True)
    return files


def browser_asset_summary(records: list[dict]) -> dict:
    status_counts = {
        status: sum(1 for record in records if record["metadata"].get("status") == status)
        for status in GENERATION_STATUSES
    }
    return {
        "total": len(records),
        "images": sum(1 for record in records if record["file_type"] == "image"),
        "videos": sum(1 for record in records if record["file_type"] == "video"),
        "favorites": sum(1 for record in records if record["metadata"].get("favorite")),
        **status_counts,
    }


def asset_timeline_summary(records: list[dict]) -> dict:
    today = date.today()
    yesterday = today - timedelta(days=1)
    groups = {"today": 0, "yesterday": 0, "older": 0}
    for record in records:
        raw_date = record.get("created_date") or record.get("modified_date") or ""
        try:
            record_date = datetime.fromisoformat(raw_date).date()
        except ValueError:
            groups["older"] += 1
            continue
        if record_date == today:
            groups["today"] += 1
        elif record_date == yesterday:
            groups["yesterday"] += 1
        else:
            groups["older"] += 1
    return groups


def browser_assets(
    name: str,
    search: str = "",
    file_type: str = "all",
    folder: str = "all",
    status: str = "all",
    favorites: bool = False,
    assigned_influencer: str = "all",
    platform: str = "all",
    tag: str = "",
    sort: str = "newest",
    limit: int = 80,
    offset: int = 0,
) -> dict:
    links = asset_links_by_path()
    prompts = prompt_lookup(name)
    exports = export_history_by_path(name)
    workflow = workflow_items_by_path(name)
    calendar = calendar_items_by_path(name)
    all_records = [asset_record(path, links, prompts, exports, workflow, calendar) for path in influencer_asset_files(name)]
    filtered = all_records
    query = search.strip().lower()
    if query:
        filtered = [
            record for record in filtered
            if query in " ".join([
                record["filename"],
                record["path"],
                record["file_type"],
                " ".join(record["metadata"].get("tags", [])),
                record["metadata"].get("notes", ""),
                record["metadata"].get("prompt_id", ""),
                record["metadata"].get("generation_model", ""),
                record["metadata"].get("status", ""),
                " ".join(record["metadata"].get("export_platforms", [])),
                record["prompt"]["title"] if record.get("prompt") else "",
                record["prompt"]["preview"] if record.get("prompt") else "",
            ]).lower()
        ]
    if file_type in {"image", "video"}:
        filtered = [record for record in filtered if record["file_type"] == file_type]
    if folder in ASSET_UPLOAD_FOLDERS or folder in {"stories", "products", *GLOBAL_ASSET_BROWSER_FOLDERS}:
        filtered = [record for record in filtered if record.get("asset_group") == folder]
    if status in GENERATION_STATUSES:
        filtered = [record for record in filtered if record["metadata"].get("status") == status]
    if favorites:
        filtered = [record for record in filtered if record["metadata"].get("favorite")]
    if assigned_influencer != "all":
        assigned = normalize_influencer(assigned_influencer)
        filtered = [
            record for record in filtered
            if (record["metadata"].get("influencer") or name) == assigned
        ]
    if platform != "all":
        platform_query = platform.strip().lower()
        filtered = [
            record for record in filtered
            if platform_query in [item.lower() for item in record["metadata"].get("export_platforms", [])]
        ]
    tag_query = tag.strip().lower()
    if tag_query:
        filtered = [
            record for record in filtered
            if tag_query in [item.lower() for item in record["metadata"].get("tags", [])]
        ]
    if sort == "oldest":
        filtered.sort(key=lambda record: record.get("created_date", ""))
    else:
        filtered.sort(key=lambda record: record.get("created_date", ""), reverse=True)
    safe_limit = max(1, min(limit, 200))
    safe_offset = max(0, offset)
    return {
        "summary": browser_asset_summary(all_records),
        "timeline": asset_timeline_summary(filtered),
        "tags": sorted({
            tag
            for record in all_records
            for tag in record["metadata"].get("tags", [])
            if tag
        }, key=str.lower),
        "total": len(filtered),
        "limit": safe_limit,
        "offset": safe_offset,
        "items": filtered[safe_offset:safe_offset + safe_limit],
    }


def infer_influencer(relative_path: Path) -> str | None:
    if not relative_path.parts:
        return None
    first = relative_path.parts[0].lower()
    for name in INFLUENCERS:
        if first == name.lower():
            return name
    return None


def infer_asset_type(relative_path: Path) -> str:
    lower_parts = [part.lower() for part in relative_path.parts]
    suffix = relative_path.suffix.lower()
    if "prompts" in lower_parts or suffix in {".txt", ".md"}:
        return "prompt"
    if "images" in lower_parts or suffix in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        return "image"
    if "videos" in lower_parts or "reels" in lower_parts or suffix in {".mp4", ".mov", ".mkv", ".webm"}:
        return "video"
    if "stories" in lower_parts:
        return "story"
    if "products" in lower_parts:
        return "product"
    if "references" in lower_parts:
        return "reference"
    if "exports" in lower_parts:
        return "export"
    return "asset"


def count_files(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for item in path.rglob("*") if item.is_file())


def recent_files(path: Path, limit: int = 6) -> list[dict]:
    if not path.exists():
        return []
    files = [item for item in path.rglob("*") if item.is_file()]
    files.sort(key=lambda item: item.stat().st_mtime, reverse=True)
    return [
        {
            "name": item.name,
            "path": str(item.relative_to(ROOT)),
            "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat(timespec="seconds"),
        }
        for item in files[:limit]
    ]


def task_counts(tasks: list[dict]) -> dict:
    open_tasks = [task for task in tasks if task.get("status") == "open"]
    today = date.today()
    due_today = 0
    overdue = 0
    for task in open_tasks:
        if not task.get("due_date"):
            continue
        due = date.fromisoformat(task["due_date"])
        if due == today:
            due_today += 1
        if due < today:
            overdue += 1
    return {
        "total": len(tasks),
        "open": len(open_tasks),
        "done": len(tasks) - len(open_tasks),
        "due_today": due_today,
        "overdue": overdue,
    }


def metadata_counts(records: list[dict]) -> dict:
    by_status: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for record in records:
        by_status[record.get("status", "inbox")] = by_status.get(record.get("status", "inbox"), 0) + 1
        by_type[record.get("asset_type", "asset")] = by_type.get(record.get("asset_type", "asset"), 0) + 1
    return {"total": len(records), "by_status": by_status, "by_type": by_type}


def daily_task_counts(tasks: list[dict]) -> dict:
    by_status: dict[str, int] = {}
    by_priority: dict[str, int] = {}
    for task in tasks:
        by_status[task.get("status", "open")] = by_status.get(task.get("status", "open"), 0) + 1
        by_priority[task.get("priority", "normal")] = by_priority.get(task.get("priority", "normal"), 0) + 1
    return {
        "total": len(tasks),
        "open": by_status.get("open", 0),
        "done": by_status.get("done", 0),
        "skipped": by_status.get("skipped", 0),
        "by_status": by_status,
        "by_priority": by_priority,
    }


def daily_tasks_for_day(tasks: list[dict], target_day: date) -> list[dict]:
    day_key = target_day.isoformat()
    items = [task for task in tasks if task.get("day") == day_key]
    priority_order = {"high": 0, "normal": 1, "low": 2}
    items.sort(key=lambda task: (task.get("status") != "open", priority_order.get(task.get("priority", "normal"), 1), task.get("created_at", "")))
    return items


def influencer_summary(name: str, tasks: list[dict], metadata: list[dict]) -> dict:
    base = ROOT / name.lower()
    related_tasks = [task for task in tasks if task.get("influencer") == name]
    related_assets = [record for record in metadata if record.get("influencer") == name]
    return {
        "name": name,
        "folders": {folder: count_files(base / folder) for folder in TRACKED_FOLDERS},
        "open_tasks": sum(1 for task in related_tasks if task.get("status") == "open"),
        "tracked_assets": len(related_assets),
        "recent_files": recent_files(base),
    }


def scan_targets() -> list[Path]:
    targets = [ROOT / folder for folder in GLOBAL_TRACKED_FOLDERS]
    for name in INFLUENCERS:
        for folder in TRACKED_FOLDERS:
            targets.append(ROOT / name.lower() / folder)
    return targets


def scan_metadata_records() -> dict:
    records = load_metadata()
    by_path = {record["path"]: record for record in records}
    added = 0
    refreshed = 0
    now = datetime.now().isoformat(timespec="seconds")
    for target in scan_targets():
        if not target.exists():
            continue
        for file_path in target.rglob("*"):
            if not file_path.is_file() or file_path.suffix.lower() not in MEDIA_EXTENSIONS:
                continue
            relative_path = file_path.relative_to(ROOT)
            key = str(relative_path)
            snapshot = file_snapshot(relative_path)
            if key in by_path:
                by_path[key].update(snapshot)
                by_path[key]["updated_at"] = now
                refreshed += 1
                continue
            record = {
                "id": uuid4().hex,
                "path": key,
                "name": file_path.name,
                "influencer": infer_influencer(relative_path),
                "asset_type": infer_asset_type(relative_path),
                "status": "inbox",
                "tags": [],
                "notes": "",
                "source_prompt": "",
                "project": "",
                "detected_at": now,
                "created_at": now,
                "updated_at": now,
                **snapshot,
            }
            records.append(record)
            by_path[key] = record
            added += 1
    save_metadata(records)
    return {"added": added, "refreshed": refreshed, "total": len(records)}




INFLUENCER_THEMES = {
    "Gianna": {
        "accent": "rosewood",
        "rgb": "136, 94, 106",
        "soft_rgb": "70, 43, 51",
    },
    "Fiona": {
        "accent": "sage",
        "rgb": "92, 116, 105",
        "soft_rgb": "38, 58, 52",
    },
    "Cressida": {
        "accent": "smoke gold",
        "rgb": "138, 118, 78",
        "soft_rgb": "64, 52, 34",
    },
}


def influencer_from_slug(value: str) -> str:
    slug = value.strip().lower().replace("_", "-")
    for name in INFLUENCERS:
        if slug in {name.lower(), name.lower().replace(" ", "-")}:
            return name
    raise HTTPException(status_code=404, detail="Influencer not found")


def recent_files_for_folders(base: Path, folders: tuple[str, ...], limit: int = 8) -> list[dict]:
    files: list[Path] = []
    for folder in folders:
        folder_path = base / folder
        if folder_path.exists():
            files.extend(item for item in folder_path.rglob("*") if item.is_file())
    files.sort(key=lambda item: item.stat().st_mtime, reverse=True)
    return [
        {
            "name": item.name,
            "path": str(item.relative_to(ROOT)),
            "extension": item.suffix.lower(),
            "asset_type": infer_asset_type(item.relative_to(ROOT)),
            "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat(timespec="seconds"),
        }
        for item in files[:limit]
    ]


def asset_section(name: str, folder: str) -> dict:
    base = ROOT / name.lower() / folder
    return {
        "name": folder,
        "count": count_files(base),
        "recent_files": recent_files(base, limit=4),
    }


def influencer_assets(name: str) -> list[dict]:
    prefix = name.lower() + "\\"
    records = [
        record for record in load_assets()
        if record.get("influencer") == name or record.get("path", "").lower().startswith(prefix)
    ]
    records.sort(key=lambda record: record.get("timestamp", ""), reverse=True)
    return records


def brand_notes(name: str) -> list[str]:
    base = ROOT / name.lower()
    for filename in ("brand_notes.md", "brand_notes.txt", "notes.md", "notes.txt"):
        note_path = base / filename
        if not note_path.exists() or not note_path.is_file():
            continue
        lines = []
        for line in note_path.read_text(encoding="utf-8", errors="replace").splitlines():
            cleaned = line.strip().lstrip("-*# ").strip()
            if cleaned:
                lines.append(cleaned)
        return lines[:8]
    return []


def influencer_prompt_records(name: str) -> list[dict]:
    records = [record for record in load_stored_prompts() if record.get("influencer") == name]
    linked_assets = linked_assets_for_prompts(name)
    calendar_by_prompt: dict[str, list[dict]] = {}
    for entry in load_calendar_entries():
        if entry.get("influencer") != name:
            continue
        prompt_id = str(entry.get("prompt_id", "")).strip()
        if prompt_id:
            calendar_by_prompt.setdefault(prompt_id, []).append({
                "id": entry.get("id", ""),
                "title": entry.get("title", "Calendar Item"),
                "scheduled_date": entry.get("scheduled_date", ""),
                "platform": entry.get("platform", ""),
                "status": normalize_calendar_status(entry.get("status")),
            })
    workflow_by_prompt: dict[str, list[dict]] = {}
    for task in load_workflow_tasks():
        if task.get("influencer") != name:
            continue
        prompt_id = str(task.get("prompt_id", "")).strip()
        if prompt_id:
            workflow_by_prompt.setdefault(prompt_id, []).append({
                "id": task.get("id", ""),
                "title": task.get("title", "Workflow Item"),
                "stage": normalize_workflow_stage(task.get("stage")),
                "progress": int(task.get("progress", 0) or 0),
            })
    for record in records:
        record.setdefault("folder", record.get("category", "general") or "general")
        record.setdefault("favorite", False)
        record.setdefault("versions", [])
        record["linked_assets"] = linked_assets.get(record.get("id", ""), [])
        record["generated_assets"] = record["linked_assets"]
        record["scheduled_posts"] = calendar_by_prompt.get(record.get("id", ""), [])
        record["related_workflow_items"] = workflow_by_prompt.get(record.get("id", ""), [])
    records.sort(key=lambda record: record.get("updated_at", record.get("created_at", "")), reverse=True)
    return records


def prompt_metrics(records: list[dict]) -> dict:
    categories = sorted({record.get("category", "general") for record in records})
    folders = sorted({record.get("folder", record.get("category", "general")) for record in records})
    rated = [record.get("quality_rating", 0) for record in records if record.get("quality_rating")]
    average_quality = round(sum(rated) / len(rated), 1) if rated else 0
    return {
        "total": len(records),
        "categories": len(categories),
        "folders": len(folders),
        "favorites": sum(1 for record in records if record.get("favorite")),
        "tags": len({tag for record in records for tag in record.get("tags", [])}),
        "average_quality": average_quality,
    }


def prompt_version_snapshot(record: dict) -> dict:
    return {
        "version_id": uuid4().hex,
        "title": record.get("title", ""),
        "category": record.get("category", "general"),
        "folder": record.get("folder", "general"),
        "tags": record.get("tags", []),
        "prompt_text": record.get("prompt_text", ""),
        "notes": record.get("notes", ""),
        "quality_rating": record.get("quality_rating", 0),
        "favorite": bool(record.get("favorite", False)),
        "captured_at": datetime.now().isoformat(timespec="seconds"),
    }


def asset_summary_from_path(path_value: str, name: str) -> dict | None:
    if not path_value:
        return None
    try:
        asset_path = safe_workspace_asset_file(path_value, influencer=name)
    except HTTPException:
        return None
    return {
        "path": str(asset_path.relative_to(ROOT)),
        "filename": asset_path.name,
        "file_type": asset_file_type(asset_path),
        "preview_url": asset_preview_url(asset_path.relative_to(ROOT)),
    }


def normalize_asset_paths(value: list[str] | str | None, fallback: str = "") -> list[str]:
    raw_paths: list[str] = []
    if isinstance(value, list):
        raw_paths.extend(str(path).strip() for path in value)
    elif isinstance(value, str) and value.strip():
        raw_paths.extend(part.strip() for part in value.split(","))
    if fallback:
        raw_paths.append(str(fallback).strip())
    cleaned: list[str] = []
    for raw_path in raw_paths:
        if raw_path and raw_path not in cleaned:
            cleaned.append(raw_path)
    return cleaned[:200]


def validated_asset_paths(paths: list[str], name: str) -> tuple[list[str], int]:
    validated: list[str] = []
    total_size = 0
    for raw_path in paths:
        asset_path = safe_workspace_asset_file(raw_path, influencer=name)
        path_key = str(asset_path.relative_to(ROOT))
        if path_key in validated:
            continue
        validated.append(path_key)
        total_size += asset_path.stat().st_size
    return validated, total_size


def decorate_calendar_entry(entry: dict, name: str, prompts: dict[str, dict]) -> dict:
    decorated = dict(entry)
    decorated["status"] = normalize_calendar_status(entry.get("status"))
    decorated["tags"] = normalize_tag_input(entry.get("tags", []))
    decorated["checklist"] = normalize_checklist(entry.get("checklist", []))
    decorated["priority"] = normalize_priority(entry.get("priority"))
    decorated["prompt"] = linked_prompt_summary(str(entry.get("prompt_id", "")), prompts)
    decorated["asset"] = asset_summary_from_path(str(entry.get("asset_path", "")), name)
    decorated["checklist_done"] = sum(1 for item in decorated["checklist"] if item.get("done"))
    decorated["checklist_total"] = len(decorated["checklist"])
    return decorated


def decorate_export_record(record: dict, name: str, prompts: dict[str, dict]) -> dict:
    decorated = dict(record)
    decorated["prompt"] = linked_prompt_summary(str(record.get("prompt_id", "")), prompts)
    decorated["asset"] = asset_summary_from_path(str(record.get("asset_path", "")), name)
    asset_paths = normalize_asset_paths(record.get("asset_paths", []), record.get("asset_path", ""))
    decorated["asset_paths"] = asset_paths
    decorated["assets"] = [asset for asset in (asset_summary_from_path(path, name) for path in asset_paths) if asset]
    decorated["file_count"] = int(record.get("file_count", len(asset_paths)) or len(asset_paths))
    decorated["total_size"] = int(record.get("total_size", 0) or 0)
    decorated["preset"] = record.get("preset", record.get("destination_platform", "Instagram"))
    return decorated


def influencer_detail(name: str) -> dict:
    base = ROOT / name.lower()
    identity = influencer_identity(name)
    prompt_files = recent_files(base / "prompts", limit=8)
    stored_prompts = influencer_prompt_records(name)
    content_files = recent_files_for_folders(base, ("images", "videos", "reels", "stories", "exports"), limit=10)
    sections = [asset_section(name, folder) for folder in ("images", "videos", "reels", "stories", "references", "products", "exports")]
    return {
        "name": name,
        "slug": name.lower(),
        "root": str(base),
        "theme": INFLUENCER_THEMES[name],
        "identity": identity,
        "asset_sections": sections,
        "assets": influencer_assets(name)[:12],
        "prompts": prompt_files,
        "stored_prompts": stored_prompts,
        "prompt_metrics": prompt_metrics(stored_prompts),
        "recent_content": content_files,
        "brand_notes": brand_notes(name),
        "folder_counts": {folder: count_files(base / folder) for folder in TRACKED_FOLDERS},
        "generated_at": datetime.now().isoformat(timespec="seconds"),
    }



def prompt_scan_targets() -> list[Path]:
    targets = [ROOT / "prompts"]
    for name in INFLUENCERS:
        targets.append(ROOT / name.lower() / "prompts")
    return targets


def prompt_category(relative_path: Path) -> str:
    parts = [part.lower() for part in relative_path.parts]
    if "prompts" not in parts:
        return "general"
    prompt_index = parts.index("prompts")
    after_prompt = relative_path.parts[prompt_index + 1:]
    if len(after_prompt) > 1:
        return after_prompt[0].replace("_", " ").replace("-", " ").strip() or "general"
    return "general"


def prompt_title(path: Path) -> str:
    return path.stem.replace("_", " ").replace("-", " ").strip().title() or path.name


def prompt_excerpt(content: str) -> str:
    compact = " ".join(content.split())
    return compact[:220] + ("..." if len(compact) > 220 else "")


def prompt_record(path: Path) -> dict:
    relative_path = path.relative_to(ROOT)
    content = path.read_text(encoding="utf-8", errors="replace")
    stat = path.stat()
    return {
        "id": str(relative_path).replace("\\", "/"),
        "title": prompt_title(path),
        "filename": path.name,
        "extension": path.suffix.lower(),
        "path": str(relative_path),
        "category": prompt_category(relative_path),
        "influencer": infer_influencer(relative_path),
        "content": content,
        "excerpt": prompt_excerpt(content),
        "markdown": path.suffix.lower() == ".md",
        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
    }


def list_prompt_records() -> list[dict]:
    records: list[dict] = []
    for target in prompt_scan_targets():
        if not target.exists():
            continue
        for path in target.rglob("*"):
            if path.is_file() and path.suffix.lower() in PROMPT_EXTENSIONS:
                records.append(prompt_record(path))
    records.sort(key=lambda record: record["modified"], reverse=True)
    return records


def prompt_archive_summary(records: list[dict]) -> dict:
    categories = sorted({record["category"] for record in records})
    influencers = sorted({record["influencer"] for record in records if record["influencer"]})
    return {
        "total": len(records),
        "categories": categories,
        "influencers": influencers,
    }

def scan_asset_log() -> dict:
    records = load_assets()
    by_path = {record["path"]: record for record in records}
    added = 0
    refreshed = 0
    missing = 0
    now = datetime.now().isoformat(timespec="seconds")
    seen_paths: set[str] = set()
    for target in scan_targets():
        if not target.exists():
            continue
        for file_path in target.rglob("*"):
            if not file_path.is_file() or file_path.suffix.lower() not in MEDIA_EXTENSIONS:
                continue
            relative_path = file_path.relative_to(ROOT)
            path_key = str(relative_path)
            seen_paths.add(path_key)
            stat = file_path.stat()
            if path_key in by_path:
                by_path[path_key]["last_seen_at"] = now
                by_path[path_key]["filename"] = file_path.name
                by_path[path_key]["extension"] = file_path.suffix.lower()
                by_path[path_key]["asset_type"] = infer_asset_type(relative_path)
                by_path[path_key]["file_size"] = stat.st_size
                by_path[path_key]["created_date"] = datetime.fromtimestamp(stat.st_ctime).isoformat(timespec="seconds")
                by_path[path_key]["modified_date"] = datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds")
                by_path[path_key]["exists"] = True
                by_path[path_key].pop("missing_at", None)
                refreshed += 1
                continue
            record = {
                "id": uuid4().hex,
                "timestamp": now,
                "last_seen_at": now,
                "filename": file_path.name,
                "extension": file_path.suffix.lower(),
                "path": path_key,
                "asset_type": infer_asset_type(relative_path),
                "influencer": None,
                "influencer_tag_status": "untagged",
                "file_size": stat.st_size,
                "created_date": datetime.fromtimestamp(stat.st_ctime).isoformat(timespec="seconds"),
                "modified_date": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
                "exists": True,
                "tags": [],
            }
            records.append(record)
            by_path[path_key] = record
            added += 1
    for record in records:
        path_key = str(record.get("path", ""))
        if path_key and path_key not in seen_paths and record.get("exists", True):
            record["exists"] = False
            record["missing_at"] = now
            missing += 1
    records.sort(key=lambda record: record.get("timestamp", ""), reverse=True)
    save_assets(records)
    return {"added": added, "refreshed": refreshed, "missing": missing, "total": len(records)}


def parse_iso_date(value: object) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def decorated_workflow_item(record: dict) -> dict:
    item = dict(record)
    name = str(item.get("influencer", ""))
    prompts = prompt_lookup(name) if name in INFLUENCERS else {}
    item["stage"] = normalize_workflow_stage(item.get("stage"))
    item["priority"] = normalize_priority(item.get("priority"))
    item["progress"] = max(0, min(int(item.get("progress", 0) or 0), 100))
    item["tags"] = normalize_tag_input(item.get("tags", []))
    item["checklist"] = normalize_checklist(item.get("checklist", []))
    item["checklist_done"] = sum(1 for check in item["checklist"] if check.get("done"))
    item["checklist_total"] = len(item["checklist"])
    item["prompt"] = linked_prompt_summary(str(item.get("prompt_id", "")), prompts)
    item["asset"] = asset_summary_from_path(str(item.get("asset_path", "")), name) if name in INFLUENCERS else None
    calendar_id = str(item.get("calendar_id", "")).strip()
    item["calendar_item"] = next((entry for entry in load_calendar_entries() if entry.get("id") == calendar_id), None) if calendar_id else None
    return item


def calendar_records_for_month(month: str | None = None) -> list[dict]:
    records = load_calendar_entries()
    if month:
        records = [record for record in records if str(record.get("scheduled_date", "")).startswith(month)]
    records.sort(key=lambda record: (record.get("scheduled_date", ""), record.get("created_at", "")))
    return records


def all_asset_options(limit: int = 300) -> list[dict]:
    options: list[dict] = []
    seen: set[str] = set()
    for name in INFLUENCERS:
        data = browser_assets(name, limit=max(1, min(limit, 200)))
        for asset in data.get("items", []):
            path_key = asset.get("path", "")
            if not path_key or path_key in seen:
                continue
            seen.add(path_key)
            options.append({
                "path": path_key,
                "filename": asset.get("filename", "Asset"),
                "influencer": asset.get("metadata", {}).get("influencer") or name,
                "file_type": asset.get("file_type", "asset"),
                "status": asset.get("metadata", {}).get("status", DEFAULT_GENERATION_STATUS),
                "favorite": bool(asset.get("metadata", {}).get("favorite")),
                "preview_url": asset.get("preview_url"),
            })
            if len(options) >= limit:
                return options
    return options


def all_prompt_options() -> list[dict]:
    prompts = []
    for prompt in load_stored_prompts():
        prompts.append({
            "id": prompt.get("id", ""),
            "title": prompt.get("title", "Prompt"),
            "influencer": prompt.get("influencer", ""),
            "category": prompt.get("category", "general"),
            "favorite": bool(prompt.get("favorite", False)),
        })
    prompts.sort(key=lambda item: (item.get("influencer", ""), item.get("title", "")))
    return prompts


def production_calendar_payload(month: str | None = None) -> dict:
    today = date.today()
    prompts_by_influencer = {name: prompt_lookup(name) for name in INFLUENCERS}
    decorated: list[dict] = []
    for record in calendar_records_for_month(month):
        name = str(record.get("influencer", ""))
        prompts = prompts_by_influencer.get(name, {})
        decorated.append(decorate_calendar_entry(record, name, prompts))
    all_records = load_calendar_entries()
    today_items = [record for record in all_records if parse_iso_date(record.get("scheduled_date")) == today]
    upcoming = [
        record for record in all_records
        if (scheduled := parse_iso_date(record.get("scheduled_date")))
        and scheduled >= today
        and normalize_calendar_status(record.get("status")) not in {"published", "archived"}
    ]
    overdue = [
        record for record in all_records
        if (scheduled := parse_iso_date(record.get("scheduled_date")))
        and scheduled < today
        and normalize_calendar_status(record.get("status")) not in {"published", "archived"}
    ]
    upcoming.sort(key=lambda record: record.get("scheduled_date", ""))
    overdue.sort(key=lambda record: record.get("scheduled_date", ""))
    week_days = [(today + timedelta(days=offset)).isoformat() for offset in range(7)]
    weekly = {day: [] for day in week_days}
    for entry in all_records:
        day = str(entry.get("scheduled_date", ""))
        if day in weekly:
            name = str(entry.get("influencer", ""))
            weekly[day].append(decorate_calendar_entry(entry, name, prompts_by_influencer.get(name, {})))
    return {
        "month": month or today.strftime("%Y-%m"),
        "statuses": list(CALENDAR_STATUSES),
        "platforms": list(CALENDAR_PLATFORMS),
        "items": decorated,
        "today": [decorate_calendar_entry(record, str(record.get("influencer", "")), prompts_by_influencer.get(str(record.get("influencer", "")), {})) for record in today_items],
        "upcoming": [decorate_calendar_entry(record, str(record.get("influencer", "")), prompts_by_influencer.get(str(record.get("influencer", "")), {})) for record in upcoming[:20]],
        "overdue": [decorate_calendar_entry(record, str(record.get("influencer", "")), prompts_by_influencer.get(str(record.get("influencer", "")), {})) for record in overdue[:20]],
        "weekly": weekly,
        "publish_counter": sum(1 for record in all_records if normalize_calendar_status(record.get("status")) == "published"),
        "scheduled_counter": sum(1 for record in all_records if normalize_calendar_status(record.get("status")) not in {"published", "archived"}),
    }


def production_workflow_payload() -> dict:
    columns = {stage: [] for stage in WORKFLOW_STAGES}
    records = load_workflow_tasks()
    for record in sorted(records, key=lambda item: item.get("updated_at", item.get("created_at", "")), reverse=True):
        item = decorated_workflow_item(record)
        columns.setdefault(item["stage"], []).append(item)
    return {
        "stages": list(WORKFLOW_STAGES),
        "columns": columns,
        "total": len(records),
        "completion_rate": round((len(columns.get("published", [])) / len(records)) * 100, 1) if records else 0,
    }


def production_exports_payload() -> dict:
    records = load_export_records()
    decorated: list[dict] = []
    for record in records:
        name = str(record.get("influencer", ""))
        decorated.append(decorate_export_record(record, name, prompt_lookup(name) if name in INFLUENCERS else {}))
    decorated.sort(key=lambda record: record.get("updated_at", record.get("created_at", "")), reverse=True)
    return {
        "presets": list(EXPORT_PRESETS),
        "platforms": list(CALENDAR_PLATFORMS) + ["Archive"],
        "summary": {
            "total": len(records),
            "ready": sum(1 for record in records if record.get("status") == "ready"),
            "scheduled": sum(1 for record in records if record.get("status") == "scheduled"),
            "exported": sum(1 for record in records if record.get("status") == "exported"),
            "history": sum(1 for record in records if record.get("status") == "history"),
        },
        "items": decorated,
    }


def build_workflow_relations() -> list[dict]:
    relations: list[dict] = []
    now = datetime.now().isoformat(timespec="seconds")

    def add_relation(source_type: str, source_id: str, target_type: str, target_id: str, influencer: str, label: str) -> None:
        if not source_id or not target_id:
            return
        relation_id = f"{source_type}:{source_id}|{target_type}:{target_id}|{label}"
        relations.append({
            "id": relation_id,
            "source_type": source_type,
            "source_id": source_id,
            "target_type": target_type,
            "target_id": target_id,
            "influencer": influencer,
            "label": label,
            "updated_at": now,
        })

    for link in load_asset_links():
        influencer = str(link.get("influencer", ""))
        prompt_id = str(link.get("prompt_id") or link.get("linked_prompt_id") or "").strip()
        add_relation("prompt", prompt_id, "asset", str(link.get("path", "")), influencer, "generated")
    for task in load_workflow_tasks():
        influencer = str(task.get("influencer", ""))
        task_id = str(task.get("id", ""))
        add_relation("prompt", str(task.get("prompt_id", "")), "workflow", task_id, influencer, "drives")
        add_relation("asset", str(task.get("asset_path", "")), "workflow", task_id, influencer, "used_in")
        add_relation("workflow", task_id, "calendar", str(task.get("calendar_id", "")), influencer, "scheduled")
    for entry in load_calendar_entries():
        influencer = str(entry.get("influencer", ""))
        calendar_id = str(entry.get("id", ""))
        add_relation("prompt", str(entry.get("prompt_id", "")), "calendar", calendar_id, influencer, "scheduled_from")
        add_relation("asset", str(entry.get("asset_path", "")), "calendar", calendar_id, influencer, "scheduled_asset")
    for export in load_export_records():
        influencer = str(export.get("influencer", ""))
        export_id = str(export.get("id", ""))
        add_relation("prompt", str(export.get("prompt_id", "")), "export", export_id, influencer, "pack_prompt")
        for path in normalize_asset_paths(export.get("asset_paths", []), export.get("asset_path", "")):
            add_relation("asset", path, "export", export_id, influencer, "packed")
    save_workflow_relations(relations)
    return relations


def production_analytics_payload() -> dict:
    today = date.today()
    assets = load_assets()
    prompts = load_stored_prompts()
    exports = load_export_records()
    calendar_items = load_calendar_entries()
    workflow_items = load_workflow_tasks()
    completed_workflow = sum(1 for item in workflow_items if normalize_workflow_stage(item.get("stage")) == "published")
    completion_rate = round((completed_workflow / len(workflow_items)) * 100, 1) if workflow_items else 0
    per_influencer = []
    for name in INFLUENCERS:
        per_influencer.append({
            "influencer": name,
            "assets": sum(1 for asset in assets if asset.get("influencer") == name or str(asset.get("path", "")).lower().startswith(name.lower())),
            "prompts": sum(1 for prompt in prompts if prompt.get("influencer") == name),
            "scheduled": sum(1 for entry in calendar_items if entry.get("influencer") == name and normalize_calendar_status(entry.get("status")) not in {"published", "archived"}),
            "exports": sum(1 for export in exports if export.get("influencer") == name),
            "workflow": sum(1 for item in workflow_items if item.get("influencer") == name),
        })
    activity = []
    for offset in range(6, -1, -1):
        current = today - timedelta(days=offset)
        key = current.isoformat()
        activity.append({
            "day": key,
            "calendar": sum(1 for entry in calendar_items if str(entry.get("scheduled_date", "")) == key),
            "workflow": sum(1 for item in workflow_items if str(item.get("updated_at", "")).startswith(key)),
            "exports": sum(1 for export in exports if str(export.get("updated_at", "")).startswith(key)),
        })
    velocity = [
        {"label": stage.title(), "value": sum(1 for item in workflow_items if normalize_workflow_stage(item.get("stage")) == stage)}
        for stage in WORKFLOW_STAGES
    ]
    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "cards": {
            "total_assets": len(assets),
            "prompts_created": len(prompts),
            "exports_completed": sum(1 for export in exports if export.get("status") in {"exported", "history"}),
            "scheduled_posts": sum(1 for entry in calendar_items if normalize_calendar_status(entry.get("status")) not in {"published", "archived"}),
            "workflow_completion_rate": completion_rate,
        },
        "per_influencer": per_influencer,
        "weekly_activity": activity,
        "production_velocity": velocity,
    }
    cache = load_analytics_cache()
    cache["latest"] = payload
    save_analytics_cache(cache)
    return payload


def production_overview(month: str | None = None) -> dict:
    relations = build_workflow_relations()
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "influencers": list(INFLUENCERS),
        "assets": all_asset_options(),
        "prompts": all_prompt_options(),
        "calendar": production_calendar_payload(month),
        "workflow": production_workflow_payload(),
        "exports": production_exports_payload(),
        "relations": {
            "total": len(relations),
            "items": relations[:200],
        },
        "analytics": production_analytics_payload(),
    }


def create_export_pack(payload: ProductionExportPackCreate) -> dict:
    name = influencer_from_slug(payload.influencer)
    asset_paths, total_size = validated_asset_paths(normalize_asset_paths(payload.asset_paths, ""), name)
    if not asset_paths:
        raise HTTPException(status_code=400, detail="Select at least one asset for an export pack")
    prompt_id = payload.prompt_id.strip()
    prompts = prompt_lookup(name)
    if prompt_id and prompt_id not in prompts:
        raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
    now = datetime.now()
    platform_key = payload.platform.lower().replace(" ", "-")
    pack_folder = EXPORT_PACKS_DIR / name.lower() / platform_key / now.strftime("%Y-%m-%d")
    pack_folder.mkdir(parents=True, exist_ok=True)
    title_slug = sanitize_filename(payload.title or f"{name}_{payload.platform}_posting_pack")
    zip_path = unique_path(pack_folder, f"{title_slug}_{now.strftime('%H%M%S')}.zip")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path_key in asset_paths:
            asset_path = safe_workspace_asset_file(path_key, influencer=name)
            archive.write(asset_path, arcname=f"{name}/{payload.platform}/{asset_path.name}")
    timestamp = datetime.now().isoformat(timespec="seconds")
    record = {
        "id": uuid4().hex,
        "influencer": name,
        "asset_path": asset_paths[0],
        "asset_paths": asset_paths,
        "prompt_id": prompt_id,
        "destination_platform": payload.platform,
        "preset": payload.preset,
        "scheduled_date": payload.scheduled_date.isoformat() if payload.scheduled_date else "",
        "status": "ready",
        "file_count": len(asset_paths),
        "total_size": total_size,
        "export_pack_path": str(zip_path.relative_to(ROOT)),
        "history": [{"status": "ready", "at": timestamp, "detail": "Posting pack prepared locally"}],
        "notes": payload.notes.strip(),
        "created_at": timestamp,
        "updated_at": timestamp,
    }
    records = load_export_records()
    records.append(record)
    save_export_records(records)
    return decorate_export_record(record, name, prompts)


def ai_overview_payload() -> dict:
    queue = load_ai_generation_queue()
    models = [decorate_ai_model(model, queue) for model in load_ai_model_registry()]
    memory = load_ai_memory()
    preferred = preferred_ai_model(models) if models else None
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "influencers": list(INFLUENCERS),
        "capabilities": list(AI_CAPABILITIES),
        "providers": build_provider_summaries(models),
        "hook_points": provider_hook_points(),
        "models": sorted(models, key=lambda model: int(model.get("priority", 99) or 99)),
        "preferred_model": preferred,
        "queue": {
            "summary": ai_queue_summary(queue),
            "items": sorted(queue, key=lambda job: job.get("updated_at", job.get("created_at", "")), reverse=True),
        },
        "memory": memory,
        "presets": memory.get("reusable_presets", {}),
        "tools": [
            {"id": action, "label": action.replace("_", " ").title(), "mock": True}
            for action in AI_WORKFLOW_ACTIONS
        ],
        "prompt_actions": [
            {"id": action, "label": action.replace("_", " ").title(), "mock": True}
            for action in AI_PROMPT_ACTIONS
        ],
        "resources": system_resource_snapshot(queue),
        "prompts": all_prompt_options(),
        "assets": all_asset_options(limit=120),
        "workflow_stages": list(WORKFLOW_STAGES),
    }


def update_ai_model_record(model_id: str, payload: AIModelUpdate) -> dict:
    records = load_ai_model_registry()
    values = model_values(payload)
    now = datetime.now().isoformat(timespec="seconds")
    for record in records:
        if record.get("id") != model_id:
            continue
        if values.get("preferred") is True:
            for other in records:
                other["preferred"] = False
        if "enabled" in values and values["enabled"] is not None:
            record["enabled"] = bool(values["enabled"])
        if "preferred" in values and values["preferred"] is not None:
            record["preferred"] = bool(values["preferred"])
            if record["preferred"]:
                record["enabled"] = True
        if "connection_state" in values and values["connection_state"] is not None:
            record["connection_state"] = values["connection_state"]
        if "vram_usage" in values and values["vram_usage"] is not None:
            record["vram_usage"] = max(0, min(int(values["vram_usage"]), 100))
        if "queue_load" in values and values["queue_load"] is not None:
            record["queue_load"] = max(0, int(values["queue_load"]))
        if "priority" in values and values["priority"] is not None:
            record["priority"] = max(1, min(int(values["priority"]), 99))
        if "tags" in values and values["tags"] is not None:
            record["tags"] = normalize_tag_input(values["tags"])
        record["last_activity"] = "Registry updated"
        record["updated_at"] = now
        save_ai_model_registry(records)
        return decorate_ai_model(record, load_ai_generation_queue())
    raise HTTPException(status_code=404, detail="AI model not found")


def reorder_ai_models(payload: AIModelReorder) -> list[dict]:
    records = load_ai_model_registry()
    order = {model_id: index + 1 for index, model_id in enumerate(payload.model_ids)}
    now = datetime.now().isoformat(timespec="seconds")
    for record in records:
        if record.get("id") in order:
            record["priority"] = order[record["id"]]
            record["updated_at"] = now
    save_ai_model_registry(records)
    queue = load_ai_generation_queue()
    return [decorate_ai_model(record, queue) for record in sorted(records, key=lambda model: int(model.get("priority", 99) or 99))]


def create_ai_generation_job(payload: AIGenerationJobCreate) -> dict:
    name = normalize_influencer(payload.influencer) or "Gianna"
    models = load_ai_model_registry()
    model = next((record for record in models if record.get("id") == payload.model_id), None)
    if not model:
        capable_models = [
            decorate_ai_model(record, [])
            for record in models
            if payload.capability in normalize_ai_capabilities(record.get("capabilities", []))
        ]
        model = preferred_ai_model(capable_models) if capable_models else preferred_ai_model(models)
    prompt_id = payload.prompt_id.strip()
    if prompt_id and prompt_id not in prompt_lookup(name):
        raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
    now = datetime.now().isoformat(timespec="seconds")
    job = {
        "id": uuid4().hex,
        "influencer": name,
        "model_id": model.get("id", ""),
        "model_name": model.get("name", model.get("provider", "AI Model")),
        "provider": model.get("provider", payload.provider or "Local API"),
        "capability": payload.capability,
        "prompt_id": prompt_id,
        "prompt_text": payload.prompt_text.strip(),
        "negative_prompt": payload.negative_prompt.strip(),
        "workflow_stage": normalize_workflow_stage(payload.workflow_stage),
        "priority": normalize_priority(payload.priority),
        "status": "queued",
        "progress": 0,
        "eta": "mock queue",
        "output_asset_path": "",
        "error": "",
        "mock": True,
        "created_at": now,
        "updated_at": now,
    }
    queue = load_ai_generation_queue()
    queue.append(job)
    save_ai_generation_queue(queue)
    append_generation_history(job, "Queued mock generation job")
    return job


def update_ai_generation_job(job_id: str, payload: AIGenerationJobUpdate) -> dict:
    queue = load_ai_generation_queue()
    values = model_values(payload)
    for job in queue:
        if job.get("id") != job_id:
            continue
        if "status" in values and values["status"] is not None:
            job["status"] = values["status"]
        if "progress" in values and values["progress"] is not None:
            job["progress"] = max(0, min(int(values["progress"]), 100))
        if "eta" in values and values["eta"] is not None:
            job["eta"] = values["eta"].strip()
        if "output_asset_path" in values and values["output_asset_path"] is not None:
            job["output_asset_path"] = values["output_asset_path"].strip()
        if "error" in values and values["error"] is not None:
            job["error"] = values["error"].strip()
        if "workflow_stage" in values and values["workflow_stage"] is not None:
            job["workflow_stage"] = normalize_workflow_stage(values["workflow_stage"])
        if job.get("status") == "completed":
            job["progress"] = 100
            job["eta"] = "complete"
        job["updated_at"] = datetime.now().isoformat(timespec="seconds")
        save_ai_generation_queue(queue)
        append_generation_history(job, f"Job updated to {job.get('status')}")
        return job
    raise HTTPException(status_code=404, detail="Generation job not found")


def save_ai_template(payload: AITemplateCreate) -> dict:
    memory = load_ai_memory()
    templates = memory.setdefault("reusable_presets", {}).setdefault("templates", [])
    record = {
        "id": uuid4().hex,
        "name": payload.name.strip(),
        "influencer": normalize_influencer(payload.influencer) or "Gianna",
        "prompt": payload.prompt.strip(),
        "negative_prompt": payload.negative_prompt.strip(),
        "style_preset": payload.style_preset.strip(),
        "shot_preset": payload.shot_preset.strip(),
        "lighting_preset": payload.lighting_preset.strip(),
        "camera_preset": payload.camera_preset.strip(),
        "blocks": [str(block).strip() for block in payload.blocks if str(block).strip()][:20],
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    templates.insert(0, record)
    memory["reusable_presets"]["templates"] = templates[:80]
    save_ai_memory(memory)
    return record

@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return read_template("index.html")


@app.get("/content-execution", response_class=HTMLResponse)
def content_execution() -> str:
    return read_template("content_execution.html")


@app.get("/manifest.json")
def manifest_file() -> Any:
    return FileResponse(MANIFEST_FILE, media_type="application/manifest+json")


@app.get("/service-worker.js")
def service_worker_file() -> Any:
    return FileResponse(SERVICE_WORKER_FILE, media_type="text/javascript")


@app.get("/production", response_class=HTMLResponse)
def production_page() -> str:
    return read_template("production.html")


@app.get("/ai", response_class=HTMLResponse)
def ai_command_center_page() -> str:
    return read_template("ai.html")




@app.get("/prompts", response_class=HTMLResponse)
def prompt_archive_page() -> str:
    return read_template("prompts.html")


@app.get("/api/prompts")
def list_prompts() -> dict:
    records = list_prompt_records()
    return {
        "summary": prompt_archive_summary(records),
        "items": records,
    }

@app.get("/influencers/{influencer_name}", response_class=HTMLResponse)
def influencer_page(influencer_name: str) -> str:
    influencer_from_slug(influencer_name)
    return read_template("influencer.html")


@app.get("/influencers/{influencer_name}/assets", response_class=HTMLResponse)
def influencer_assets_page(influencer_name: str) -> str:
    influencer_from_slug(influencer_name)
    return read_template("asset_browser.html")


@app.get("/api/influencers/{influencer_name}")
def influencer_api(influencer_name: str) -> dict:
    return influencer_detail(influencer_from_slug(influencer_name))


@app.get("/api/influencers/{influencer_name}/identity")
def influencer_identity_api(influencer_name: str) -> dict:
    return influencer_identity(influencer_from_slug(influencer_name))


@app.patch("/api/influencers/{influencer_name}/identity")
def update_influencer_identity_api(influencer_name: str, payload: IdentityUpdate) -> dict:
    return save_influencer_identity(influencer_from_slug(influencer_name), payload)


@app.post("/api/influencers/{influencer_name}/profile/avatar")
async def upload_influencer_avatar(influencer_name: str, req: Request, filename: str = "") -> dict:
    upload_name = filename or req.headers.get("x-filename", PROFILE_AVATAR_FILE)
    content = await req.body()
    return save_profile_upload(influencer_from_slug(influencer_name), content, upload_name, PROFILE_AVATAR_FILE)


@app.post("/api/influencers/{influencer_name}/profile/banner")
async def upload_influencer_banner(influencer_name: str, req: Request, filename: str = "") -> dict:
    upload_name = filename or req.headers.get("x-filename", PROFILE_BANNER_FILE)
    content = await req.body()
    return save_profile_upload(influencer_from_slug(influencer_name), content, upload_name, PROFILE_BANNER_FILE)


@app.post("/api/influencers/{influencer_name}/assets/upload", status_code=201)
async def upload_influencer_asset(
    influencer_name: str,
    req: Request,
    folder: str = "images",
    filename: str = "",
) -> dict:
    upload_name = filename or req.headers.get("x-filename", "asset")
    content = await req.body()
    return save_asset_upload(influencer_from_slug(influencer_name), content, upload_name, folder)


@app.get("/api/influencers/{influencer_name}/assets")
def influencer_assets_api(
    influencer_name: str,
    search: str = "",
    type: str = "all",
    folder: str = "all",
    status: str = "all",
    favorites: bool = False,
    influencer: str = "all",
    platform: str = "all",
    tag: str = "",
    sort: str = "newest",
    limit: int = 80,
    offset: int = 0,
) -> dict:
    name = influencer_from_slug(influencer_name)
    return browser_assets(
        name,
        search=search,
        file_type=type,
        folder=folder,
        status=status,
        favorites=favorites,
        assigned_influencer=influencer,
        platform=platform,
        tag=tag,
        sort=sort,
        limit=limit,
        offset=offset,
    )


@app.post("/api/influencers/{influencer_name}/assets/scan")
def scan_influencer_assets(influencer_name: str) -> dict:
    name = influencer_from_slug(influencer_name)
    asset_log = scan_asset_log()
    metadata_log = scan_metadata_records()
    return {
        "influencer": name,
        "asset_log": asset_log,
        "metadata_log": metadata_log,
        "browser": browser_assets(name, limit=1),
    }


@app.post("/api/influencers/{influencer_name}/assets/bulk")
def bulk_update_assets(influencer_name: str, payload: AssetBulkUpdate) -> dict:
    name = influencer_from_slug(influencer_name)
    if not payload.paths:
        raise HTTPException(status_code=400, detail="Select at least one asset")
    assigned_influencer = normalize_influencer(payload.influencer) if payload.influencer else None
    incoming_tags = normalize_tags(payload.tags)
    incoming_platforms = normalize_export_platforms(payload.export_platforms)
    records = load_asset_links()
    records_by_path = {record.get("path", ""): record for record in records}
    now = datetime.now().isoformat(timespec="seconds")
    changed: list[dict] = []
    moved: list[dict] = []
    for raw_path in payload.paths:
        asset_path = safe_workspace_asset_file(raw_path, influencer=name)
        asset_path, old_key, path_key = move_asset_with_links(asset_path, name, payload.target_folder.strip().lower(), records)
        if old_key != path_key:
            moved.append({"from": old_key, "to": path_key})
            records_by_path = {record.get("path", ""): record for record in records}
        record = records_by_path.get(path_key)
        if not record:
            record = {
                "id": uuid4().hex,
                "schema_version": 1,
                "path": path_key,
                "filename": asset_path.name,
                "file_extension": asset_path.suffix.lower(),
                "file_type": asset_file_type(asset_path),
                "prompt_id": "",
                "linked_prompt_id": "",
                "generation_model": "",
                "tags": [],
                "notes": "",
                "status": DEFAULT_GENERATION_STATUS,
                "favorite": False,
                "export_platforms": [],
                "created_at": now,
                "status_changed_at": now,
            }
            records.append(record)
            records_by_path[path_key] = record
        previous_status = normalize_generation_status(record.get("status"))
        if assigned_influencer:
            record["influencer"] = assigned_influencer
        else:
            record.setdefault("influencer", name)
        if incoming_tags:
            record["tags"] = merge_asset_tags(normalize_tag_input(record.get("tags", [])), incoming_tags)
        if payload.status:
            record["status"] = normalize_generation_status(payload.status)
        else:
            record["status"] = normalize_generation_status(record.get("status"))
        if payload.favorite is not None:
            record["favorite"] = payload.favorite
        if incoming_platforms:
            record["export_platforms"] = merge_asset_tags(normalize_export_platforms(record.get("export_platforms", [])), incoming_platforms)
        record["filename"] = asset_path.name
        record["file_extension"] = asset_path.suffix.lower()
        record["file_type"] = asset_file_type(asset_path)
        record["updated_at"] = now
        if previous_status != record["status"] or not record.get("status_changed_at"):
            record["status_changed_at"] = now
        if record["status"] == "exported":
            record.setdefault("exported_at", now)
        changed.append(dict(record))
    save_asset_links(records)
    scan_asset_log()
    return {
        "updated": len(changed),
        "moved": moved,
        "items": changed,
        "summary": browser_assets(name)["summary"],
    }


@app.post("/api/influencers/{influencer_name}/assets/open-folder")
def open_asset_folder(influencer_name: str, payload: AssetPathAction) -> dict:
    name = influencer_from_slug(influencer_name)
    asset_path = safe_workspace_asset_file(payload.path, influencer=name)
    folder = asset_path.parent.resolve()
    try:
        folder.relative_to(ROOT)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Folder must stay inside the OS folder") from exc
    if not hasattr(os, "startfile"):
        raise HTTPException(status_code=501, detail="Folder opening is only available on Windows")
    try:
        os.startfile(str(folder))  # type: ignore[attr-defined]
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Unable to open asset folder") from exc
    return {
        "opened": True,
        "path": str(asset_path.relative_to(ROOT)),
        "folder": str(folder),
    }


@app.patch("/api/influencers/{influencer_name}/assets/metadata")
def update_asset_link(influencer_name: str, payload: AssetLinkUpdate) -> dict:
    name = influencer_from_slug(influencer_name)
    relative_path = safe_relative_path(payload.path)
    asset_path = safe_workspace_asset_file(str(relative_path), influencer=name)
    path_key = str(relative_path)
    prompt_id = (payload.prompt_id or payload.linked_prompt_id).strip()
    prompts = prompt_lookup(name)
    if prompt_id and prompt_id not in prompts:
        raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
    assigned_influencer = normalize_influencer(payload.influencer) or name
    records = load_asset_links()
    now = datetime.now().isoformat(timespec="seconds")
    generation_memory = {
        "schema_version": 1,
        "influencer": assigned_influencer,
        "path": path_key,
        "filename": asset_path.name,
        "file_extension": asset_path.suffix.lower(),
        "file_type": asset_file_type(asset_path),
        "prompt_id": prompt_id,
        "linked_prompt_id": prompt_id,
        "generation_model": payload.generation_model.strip(),
        "tags": normalize_tags(payload.tags),
        "notes": payload.notes.strip(),
        "status": normalize_generation_status(payload.status),
        "favorite": payload.favorite,
        "export_platforms": normalize_export_platforms(payload.export_platforms),
        "updated_at": now,
    }
    for record in records:
        if record.get("path") != path_key:
            continue
        previous_status = normalize_generation_status(record.get("status"))
        record.update(generation_memory)
        if not record.get("created_at"):
            record["created_at"] = now
        if previous_status != generation_memory["status"] or not record.get("status_changed_at"):
            record["status_changed_at"] = now
        if generation_memory["status"] == "exported":
            record.setdefault("exported_at", now)
        save_asset_links(records)
        return record
    record = {
        "id": uuid4().hex,
        "created_at": now,
        "status_changed_at": now,
        **generation_memory,
    }
    if generation_memory["status"] == "exported":
        record["exported_at"] = now
    records.append(record)
    save_asset_links(records)
    return record


@app.get("/media/{relative_path:path}")
def media_file(relative_path: str) -> Any:
    return FileResponse(safe_asset_file(relative_path))


@app.get("/api/influencers/{influencer_name}/prompts")
def influencer_prompts_api(influencer_name: str) -> dict:
    name = influencer_from_slug(influencer_name)
    records = influencer_prompt_records(name)
    return {
        "summary": prompt_metrics(records),
        "items": records,
    }


@app.post("/api/influencers/{influencer_name}/prompts", status_code=201)
def create_influencer_prompt(influencer_name: str, payload: PromptCreate) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = load_stored_prompts()
    now = datetime.now().isoformat(timespec="seconds")
    record = {
        "id": uuid4().hex,
        "influencer": name,
        "title": payload.title.strip(),
        "category": payload.category.strip().lower() or "general",
        "folder": payload.folder.strip().lower() or payload.category.strip().lower() or "general",
        "tags": normalize_tag_input(payload.tags),
        "prompt_text": payload.prompt_text.strip(),
        "notes": payload.notes.strip(),
        "quality_rating": payload.quality_rating,
        "favorite": payload.favorite,
        "versions": [],
        "created_at": now,
        "updated_at": now,
    }
    prompts.append(record)
    save_stored_prompts(prompts)
    return record


@app.patch("/api/influencers/{influencer_name}/prompts/{prompt_id}")
def update_influencer_prompt(influencer_name: str, prompt_id: str, payload: PromptUpdate) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = load_stored_prompts()
    values = model_values(payload)
    now = datetime.now().isoformat(timespec="seconds")
    for prompt in prompts:
        if prompt.get("id") != prompt_id or prompt.get("influencer") != name:
            continue
        versions = prompt.setdefault("versions", [])
        versions.append(prompt_version_snapshot(prompt))
        prompt["title"] = values.get("title", prompt.get("title", "")).strip()
        prompt["category"] = values.get("category", prompt.get("category", "general")).strip().lower() or "general"
        prompt["folder"] = values.get("folder", prompt.get("folder", prompt["category"])).strip().lower() or prompt["category"]
        if "tags" in values:
            prompt["tags"] = normalize_tag_input(values["tags"])
        prompt["prompt_text"] = values.get("prompt_text", prompt.get("prompt_text", "")).strip()
        prompt["notes"] = values.get("notes", prompt.get("notes", "")).strip()
        prompt["quality_rating"] = values.get("quality_rating", prompt.get("quality_rating", 3))
        prompt["favorite"] = values.get("favorite", prompt.get("favorite", False))
        prompt["updated_at"] = now
        save_stored_prompts(prompts)
        return prompt
    raise HTTPException(status_code=404, detail="Prompt not found")


@app.post("/api/influencers/{influencer_name}/prompts/{prompt_id}/duplicate", status_code=201)
def duplicate_influencer_prompt(influencer_name: str, prompt_id: str) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = load_stored_prompts()
    now = datetime.now().isoformat(timespec="seconds")
    for prompt in prompts:
        if prompt.get("id") != prompt_id or prompt.get("influencer") != name:
            continue
        duplicate = {
            **prompt,
            "id": uuid4().hex,
            "title": f"{prompt.get('title', 'Prompt')} Copy",
            "favorite": False,
            "versions": [prompt_version_snapshot(prompt)],
            "created_at": now,
            "updated_at": now,
        }
        prompts.append(duplicate)
        save_stored_prompts(prompts)
        return duplicate
    raise HTTPException(status_code=404, detail="Prompt not found")


@app.delete("/api/influencers/{influencer_name}/prompts/{prompt_id}")
def delete_influencer_prompt(influencer_name: str, prompt_id: str) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = load_stored_prompts()
    kept_prompts = [
        prompt for prompt in prompts
        if not (prompt.get("id") == prompt_id and prompt.get("influencer") == name)
    ]
    if len(kept_prompts) == len(prompts):
        raise HTTPException(status_code=404, detail="Prompt not found")
    save_stored_prompts(kept_prompts)
    return {
        "deleted": True,
        "id": prompt_id,
        "influencer": name,
    }


@app.get("/api/influencers/{influencer_name}/workflow")
def influencer_workflow(influencer_name: str, scope: str = "workspace") -> dict:
    name = influencer_from_slug(influencer_name)
    if scope == "all":
        items = [record for record in load_workflow_tasks() if record.get("influencer") in INFLUENCERS]
    else:
        items = [record for record in load_workflow_tasks() if record.get("influencer") == name]
    columns = {stage: [] for stage in WORKFLOW_STAGES}
    for item in sorted(items, key=lambda record: record.get("updated_at", record.get("created_at", "")), reverse=True):
        item["stage"] = normalize_workflow_stage(item.get("stage"))
        item["priority"] = normalize_priority(item.get("priority"))
        item["progress"] = max(0, min(int(item.get("progress", 0) or 0), 100))
        item["tags"] = normalize_tag_input(item.get("tags", []))
        item["checklist"] = normalize_checklist(item.get("checklist", []))
        columns.setdefault(item["stage"], []).append(item)
    return {
        "stages": list(WORKFLOW_STAGES),
        "columns": columns,
        "total": len(items),
        "scope": scope,
    }


@app.post("/api/influencers/{influencer_name}/workflow", status_code=201)
def create_workflow_task(influencer_name: str, payload: WorkflowTaskCreate) -> dict:
    name = influencer_from_slug(influencer_name)
    records = load_workflow_tasks()
    now = datetime.now().isoformat(timespec="seconds")
    asset_path = str(safe_workspace_asset_file(payload.asset_path, influencer=name).relative_to(ROOT)) if payload.asset_path else ""
    prompt_id = payload.prompt_id.strip()
    if prompt_id and prompt_id not in prompt_lookup(name):
        raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
    record = {
        "id": uuid4().hex,
        "influencer": name,
        "title": payload.title.strip(),
        "stage": normalize_workflow_stage(payload.stage),
        "notes": payload.notes.strip(),
        "platform": payload.platform.strip(),
        "due_date": payload.due_date.isoformat() if payload.due_date else "",
        "asset_path": asset_path,
        "prompt_id": prompt_id,
        "calendar_id": payload.calendar_id.strip(),
        "priority": normalize_priority(payload.priority),
        "progress": payload.progress,
        "tags": normalize_tag_input(payload.tags),
        "checklist": normalize_checklist(payload.checklist),
        "created_at": now,
        "updated_at": now,
    }
    records.append(record)
    save_workflow_tasks(records)
    return record


@app.patch("/api/influencers/{influencer_name}/workflow/{task_id}")
def update_workflow_task(influencer_name: str, task_id: str, payload: WorkflowTaskUpdate) -> dict:
    name = influencer_from_slug(influencer_name)
    records = load_workflow_tasks()
    values = model_values(payload)
    for record in records:
        if record.get("id") != task_id or record.get("influencer") != name:
            continue
        if "title" in values and values["title"] is not None:
            record["title"] = values["title"].strip()
        if "stage" in values and values["stage"] is not None:
            record["stage"] = normalize_workflow_stage(values["stage"])
        if "notes" in values and values["notes"] is not None:
            record["notes"] = values["notes"].strip()
        if "platform" in values and values["platform"] is not None:
            record["platform"] = values["platform"].strip()
        if "due_date" in values:
            record["due_date"] = values["due_date"].isoformat() if values["due_date"] else ""
        if "asset_path" in values and values["asset_path"] is not None:
            record["asset_path"] = str(safe_workspace_asset_file(values["asset_path"], influencer=name).relative_to(ROOT)) if values["asset_path"] else ""
        if "prompt_id" in values and values["prompt_id"] is not None:
            prompt_id = values["prompt_id"].strip()
            if prompt_id and prompt_id not in prompt_lookup(name):
                raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
            record["prompt_id"] = prompt_id
        if "calendar_id" in values and values["calendar_id"] is not None:
            record["calendar_id"] = values["calendar_id"].strip()
        if "priority" in values and values["priority"] is not None:
            record["priority"] = normalize_priority(values["priority"])
        if "progress" in values and values["progress"] is not None:
            record["progress"] = max(0, min(int(values["progress"]), 100))
        if "tags" in values and values["tags"] is not None:
            record["tags"] = normalize_tag_input(values["tags"])
        if "checklist" in values and values["checklist"] is not None:
            record["checklist"] = normalize_checklist(values["checklist"])
        record["updated_at"] = datetime.now().isoformat(timespec="seconds")
        save_workflow_tasks(records)
        return record
    raise HTTPException(status_code=404, detail="Workflow task not found")


@app.get("/api/influencers/{influencer_name}/calendar")
def influencer_calendar(influencer_name: str, month: str | None = None) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = prompt_lookup(name)
    records = [record for record in load_calendar_entries() if record.get("influencer") == name]
    if month:
        records = [record for record in records if str(record.get("scheduled_date", "")).startswith(month)]
    records.sort(key=lambda record: (record.get("scheduled_date", ""), record.get("created_at", "")))
    return {
        "platforms": list(CALENDAR_PLATFORMS),
        "statuses": list(CALENDAR_STATUSES),
        "items": [decorate_calendar_entry(record, name, prompts) for record in records],
        "total": len(records),
    }


@app.post("/api/influencers/{influencer_name}/calendar", status_code=201)
def create_calendar_entry(influencer_name: str, payload: CalendarEntryCreate) -> dict:
    name = influencer_from_slug(influencer_name)
    records = load_calendar_entries()
    now = datetime.now().isoformat(timespec="seconds")
    asset_path = str(safe_workspace_asset_file(payload.asset_path, influencer=name).relative_to(ROOT)) if payload.asset_path else ""
    prompts = prompt_lookup(name)
    prompt_id = payload.prompt_id.strip()
    if prompt_id and prompt_id not in prompts:
        raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
    record = {
        "id": uuid4().hex,
        "influencer": name,
        "title": payload.title.strip(),
        "scheduled_date": payload.scheduled_date.isoformat(),
        "platform": payload.platform,
        "asset_path": asset_path,
        "prompt_id": prompt_id,
        "content_type": payload.content_type.strip(),
        "notes": payload.notes.strip(),
        "status": normalize_calendar_status(payload.status),
        "tags": normalize_tag_input(payload.tags),
        "checklist": normalize_checklist(payload.checklist),
        "priority": normalize_priority(payload.priority),
        "created_at": now,
        "updated_at": now,
    }
    records.append(record)
    save_calendar_entries(records)
    return record


@app.patch("/api/influencers/{influencer_name}/calendar/{entry_id}")
def update_calendar_entry(influencer_name: str, entry_id: str, payload: CalendarEntryUpdate) -> dict:
    name = influencer_from_slug(influencer_name)
    records = load_calendar_entries()
    values = model_values(payload)
    for record in records:
        if record.get("id") != entry_id or record.get("influencer") != name:
            continue
        for key in ("title", "content_type", "notes", "status", "platform"):
            if key in values and values[key] is not None:
                record[key] = values[key].strip() if isinstance(values[key], str) else values[key]
        if "status" in values and values["status"] is not None:
            record["status"] = normalize_calendar_status(values["status"])
        if "scheduled_date" in values and values["scheduled_date"] is not None:
            record["scheduled_date"] = values["scheduled_date"].isoformat()
        if "asset_path" in values and values["asset_path"] is not None:
            record["asset_path"] = str(safe_workspace_asset_file(values["asset_path"], influencer=name).relative_to(ROOT)) if values["asset_path"] else ""
        if "prompt_id" in values and values["prompt_id"] is not None:
            prompt_id = values["prompt_id"].strip()
            if prompt_id and prompt_id not in prompt_lookup(name):
                raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
            record["prompt_id"] = prompt_id
        if "tags" in values and values["tags"] is not None:
            record["tags"] = normalize_tag_input(values["tags"])
        if "checklist" in values and values["checklist"] is not None:
            record["checklist"] = normalize_checklist(values["checklist"])
        if "priority" in values and values["priority"] is not None:
            record["priority"] = normalize_priority(values["priority"])
        record["updated_at"] = datetime.now().isoformat(timespec="seconds")
        save_calendar_entries(records)
        return record
    raise HTTPException(status_code=404, detail="Calendar entry not found")


@app.get("/api/influencers/{influencer_name}/analytics")
def influencer_analytics(influencer_name: str) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = influencer_prompt_records(name)
    assets = browser_assets(name)["summary"]
    workflow = [record for record in load_workflow_tasks() if record.get("influencer") == name]
    calendar = [record for record in load_calendar_entries() if record.get("influencer") == name]
    exports = [record for record in load_export_records() if record.get("influencer") == name]
    return {
        "engagement": {"label": "Engagement", "value": "Ready", "detail": "Placeholder for manual analytics imports"},
        "exports": {"label": "Exports", "value": assets.get("exported", 0), "detail": "Assets marked exported in generation memory"},
        "posting_frequency": {"label": "Planner", "value": len(calendar), "detail": "Calendar entries for this workspace"},
        "top_prompts": {"label": "Favorite Prompts", "value": sum(1 for prompt in prompts if prompt.get("favorite")), "detail": "Favorite prompt records"},
        "best_assets": {"label": "Edited Assets", "value": assets.get("edited", 0), "detail": "Assets marked edited"},
        "workflow": {"label": "Workflow Tasks", "value": len(workflow), "detail": "Kanban cards across production stages"},
        "export_center": {"label": "Export Records", "value": len(exports), "detail": "Scheduled exports and manual export history"},
    }


@app.get("/api/influencers/{influencer_name}/exports")
def influencer_exports(influencer_name: str) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = prompt_lookup(name)
    records = [record for record in load_export_records() if record.get("influencer") == name]
    records.sort(key=lambda record: record.get("updated_at", record.get("created_at", "")), reverse=True)
    summary = {
        "total": len(records),
        "queued": sum(1 for record in records if record.get("status") == "queued"),
        "preparing": sum(1 for record in records if record.get("status") == "preparing"),
        "ready": sum(1 for record in records if record.get("status") == "ready"),
        "scheduled": sum(1 for record in records if record.get("status") == "scheduled"),
        "exported": sum(1 for record in records if record.get("status") == "exported"),
        "history": sum(1 for record in records if record.get("status") == "history"),
    }
    return {
        "platforms": list(CALENDAR_PLATFORMS) + ["Archive"],
        "presets": list(EXPORT_PRESETS),
        "summary": summary,
        "items": [decorate_export_record(record, name, prompts) for record in records],
    }


@app.post("/api/influencers/{influencer_name}/exports", status_code=201)
def create_export_record(influencer_name: str, payload: ExportRecordCreate) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = prompt_lookup(name)
    prompt_id = payload.prompt_id.strip()
    if prompt_id and prompt_id not in prompts:
        raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
    asset_paths, total_size = validated_asset_paths(normalize_asset_paths(payload.asset_paths, payload.asset_path), name)
    asset_path = asset_paths[0] if asset_paths else ""
    now = datetime.now().isoformat(timespec="seconds")
    record = {
        "id": uuid4().hex,
        "influencer": name,
        "asset_path": asset_path,
        "asset_paths": asset_paths,
        "prompt_id": prompt_id,
        "destination_platform": payload.destination_platform,
        "preset": payload.preset,
        "scheduled_date": payload.scheduled_date.isoformat() if payload.scheduled_date else "",
        "status": payload.status,
        "file_count": len(asset_paths),
        "total_size": total_size,
        "export_pack_path": "",
        "history": [],
        "notes": payload.notes.strip(),
        "created_at": now,
        "updated_at": now,
    }
    records = load_export_records()
    records.append(record)
    save_export_records(records)
    return decorate_export_record(record, name, prompts)


@app.patch("/api/influencers/{influencer_name}/exports/{export_id}")
def update_export_record(influencer_name: str, export_id: str, payload: ExportRecordUpdate) -> dict:
    name = influencer_from_slug(influencer_name)
    prompts = prompt_lookup(name)
    values = model_values(payload)
    records = load_export_records()
    for record in records:
        if record.get("id") != export_id or record.get("influencer") != name:
            continue
        if "asset_path" in values and values["asset_path"] is not None:
            asset_paths, total_size = validated_asset_paths(normalize_asset_paths(record.get("asset_paths", []), values["asset_path"]), name) if values["asset_path"] else ([], 0)
            record["asset_paths"] = asset_paths
            record["asset_path"] = asset_paths[0] if asset_paths else ""
            record["file_count"] = len(asset_paths)
            record["total_size"] = total_size
        if "asset_paths" in values and values["asset_paths"] is not None:
            asset_paths, total_size = validated_asset_paths(normalize_asset_paths(values["asset_paths"], ""), name)
            record["asset_paths"] = asset_paths
            record["asset_path"] = asset_paths[0] if asset_paths else ""
            record["file_count"] = len(asset_paths)
            record["total_size"] = total_size
        if "prompt_id" in values and values["prompt_id"] is not None:
            prompt_id = values["prompt_id"].strip()
            if prompt_id and prompt_id not in prompts:
                raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
            record["prompt_id"] = prompt_id
        for key in ("destination_platform", "preset", "status", "notes"):
            if key in values and values[key] is not None:
                record[key] = values[key].strip() if isinstance(values[key], str) else values[key]
        if "scheduled_date" in values:
            record["scheduled_date"] = values["scheduled_date"].isoformat() if values["scheduled_date"] else ""
        record["updated_at"] = datetime.now().isoformat(timespec="seconds")
        save_export_records(records)
        return decorate_export_record(record, name, prompts)
    raise HTTPException(status_code=404, detail="Export record not found")


@app.get("/api/production/overview")
def production_overview_api(month: str | None = None) -> dict:
    return production_overview(month)


@app.post("/api/production/calendar", status_code=201)
def create_production_calendar_entry(payload: ProductionCalendarCreate) -> dict:
    return create_calendar_entry(payload.influencer, payload)


@app.patch("/api/production/calendar/{entry_id}")
def update_production_calendar_entry(entry_id: str, payload: CalendarEntryUpdate) -> dict:
    for record in load_calendar_entries():
        if record.get("id") == entry_id:
            return update_calendar_entry(str(record.get("influencer", "")), entry_id, payload)
    raise HTTPException(status_code=404, detail="Calendar entry not found")


@app.post("/api/production/workflow", status_code=201)
def create_production_workflow_task(payload: ProductionWorkflowCreate) -> dict:
    return create_workflow_task(payload.influencer, payload)


@app.patch("/api/production/workflow/{task_id}")
def update_production_workflow_task(task_id: str, payload: WorkflowTaskUpdate) -> dict:
    for record in load_workflow_tasks():
        if record.get("id") == task_id:
            return update_workflow_task(str(record.get("influencer", "")), task_id, payload)
    raise HTTPException(status_code=404, detail="Workflow task not found")


@app.get("/api/production/exports")
def production_exports_api() -> dict:
    return production_exports_payload()


@app.post("/api/production/exports/prepare-pack", status_code=201)
def prepare_production_export_pack(payload: ProductionExportPackCreate) -> dict:
    return create_export_pack(payload)


@app.get("/api/production/relations")
def production_relations_api() -> dict:
    relations = build_workflow_relations()
    return {"total": len(relations), "items": relations}


@app.get("/api/production/analytics")
def production_analytics_api() -> dict:
    return production_analytics_payload()


@app.get("/api/ai/overview")
def ai_overview_api() -> dict:
    return ai_overview_payload()


@app.get("/api/ai/models")
def ai_models_api() -> dict:
    queue = load_ai_generation_queue()
    models = [decorate_ai_model(model, queue) for model in load_ai_model_registry()]
    return {
        "providers": build_provider_summaries(models),
        "items": sorted(models, key=lambda model: int(model.get("priority", 99) or 99)),
        "preferred_model": preferred_ai_model(models) if models else None,
    }


@app.patch("/api/ai/models/{model_id}")
def update_ai_model_api(model_id: str, payload: AIModelUpdate) -> dict:
    return update_ai_model_record(model_id, payload)


@app.post("/api/ai/models/reorder")
def reorder_ai_models_api(payload: AIModelReorder) -> dict:
    return {"items": reorder_ai_models(payload)}


@app.get("/api/ai/queue")
def ai_generation_queue_api() -> dict:
    queue = load_ai_generation_queue()
    return {
        "summary": ai_queue_summary(queue),
        "items": sorted(queue, key=lambda job: job.get("updated_at", job.get("created_at", "")), reverse=True),
    }


@app.post("/api/ai/queue", status_code=201)
def create_ai_generation_job_api(payload: AIGenerationJobCreate) -> dict:
    return create_ai_generation_job(payload)


@app.patch("/api/ai/queue/{job_id}")
def update_ai_generation_job_api(job_id: str, payload: AIGenerationJobUpdate) -> dict:
    return update_ai_generation_job(job_id, payload)


@app.post("/api/ai/queue/{job_id}/retry")
def retry_ai_generation_job_api(job_id: str) -> dict:
    return update_ai_generation_job(job_id, AIGenerationJobUpdate(status="queued", progress=0, eta="mock retry"))


@app.post("/api/ai/queue/{job_id}/cancel")
def cancel_ai_generation_job_api(job_id: str) -> dict:
    return update_ai_generation_job(job_id, AIGenerationJobUpdate(status="cancelled", eta="cancelled"))


@app.post("/api/ai/prompt-action")
def ai_prompt_action_api(payload: AIPromptActionPayload) -> dict:
    values = model_values(payload)
    values["influencer"] = normalize_influencer(values.get("influencer")) or "Gianna"
    response = mock_prompt_response(payload.action, values)
    append_prompt_history(values, response)
    append_ai_action({
        "id": uuid4().hex,
        "type": "prompt_assistant",
        "action": payload.action,
        "influencer": values["influencer"],
        "result": response.get("result"),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    })
    return response


@app.get("/api/ai/templates")
def ai_templates_api() -> dict:
    presets = load_ai_memory().get("reusable_presets", {})
    return {"items": presets.get("templates", []), "presets": presets}


@app.post("/api/ai/templates", status_code=201)
def create_ai_template_api(payload: AITemplateCreate) -> dict:
    return save_ai_template(payload)


# Register Content Execution System Routes
from dashboard.content_execution_api import register_content_execution_routes
register_content_execution_routes(app)

@app.post("/api/ai/workflow-action")
def ai_workflow_action_api(payload: AIWorkflowActionPayload) -> dict:
    values = model_values(payload)
    values["influencer"] = normalize_influencer(values.get("influencer")) or "Gianna"
    if values.get("asset_path"):
        safe_workspace_asset_file(values["asset_path"], influencer=values["influencer"])
    prompt_id = values.get("prompt_id", "").strip()
    if prompt_id and prompt_id not in prompt_lookup(values["influencer"]):
        raise HTTPException(status_code=400, detail="Prompt ID is not available in this influencer workspace")
    response = mock_workflow_action(payload.action, values)
    runtime_task = create_runtime_task(payload.action, values)
    append_ai_action({
        "id": uuid4().hex,
        "type": "workflow_action",
        "action": payload.action,
        "influencer": values["influencer"],
        "asset_path": values.get("asset_path", ""),
        "prompt_id": prompt_id,
        "result": response.get("result"),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    })
    response["runtime_task"] = runtime_task
    return response


@app.get("/api/ai/resources")
def ai_resources_api() -> dict:
    return system_resource_snapshot(load_ai_generation_queue())


@app.get("/api/search")
def global_search(q: str = "", influencer: str = "all") -> dict:
    query = q.strip().lower()
    influencer_filter = influencer_from_slug(influencer) if influencer != "all" else ""
    results: list[dict] = []
    for name in INFLUENCERS:
        if influencer_filter and name != influencer_filter:
            continue
        haystack = f"{name} {name.lower()}"
        if not query or query in haystack:
            results.append({"type": "influencer", "title": name, "detail": "Workspace", "url": f"/influencers/{name.lower()}"})
    for prompt in load_stored_prompts():
        if influencer_filter and prompt.get("influencer") != influencer_filter:
            continue
        haystack = " ".join([prompt.get("title", ""), prompt.get("category", ""), prompt.get("folder", ""), prompt.get("prompt_text", ""), prompt.get("notes", ""), " ".join(prompt.get("tags", []))]).lower()
        if query and query not in haystack:
            continue
        results.append({"type": "prompt", "title": prompt.get("title", "Prompt"), "detail": prompt.get("category", "general"), "url": f"/influencers/{prompt.get('influencer', '').lower()}#prompts"})
    for task in load_daily_tasks() + load_workflow_tasks():
        if influencer_filter and task.get("influencer") != influencer_filter:
            continue
        stage = normalize_workflow_stage(task.get("stage")) if task.get("stage") else task.get("category", "")
        haystack = " ".join([task.get("title", ""), task.get("category", ""), stage, task.get("notes", "")]).lower()
        if query and query not in haystack:
            continue
        results.append({"type": "task", "title": task.get("title", "Task"), "detail": stage or "task", "url": f"/influencers/{task.get('influencer', '').lower()}" if task.get("influencer") else "/"})
    for asset in load_assets():
        if influencer_filter and asset.get("influencer") != influencer_filter and not str(asset.get("path", "")).lower().startswith(influencer_filter.lower()):
            continue
        haystack = " ".join([asset.get("filename", ""), asset.get("path", ""), asset.get("asset_type", ""), " ".join(asset.get("tags", []))]).lower()
        if query and query not in haystack:
            continue
        asset_influencer = asset.get("influencer") or infer_influencer(Path(str(asset.get("path", ""))))
        results.append({"type": "asset", "title": asset.get("filename", "Asset"), "detail": asset.get("path", ""), "url": f"/influencers/{asset_influencer.lower()}/assets" if asset_influencer else "/"})
    for link in load_asset_links():
        if influencer_filter and link.get("influencer") != influencer_filter:
            continue
        haystack = " ".join([link.get("filename", ""), link.get("path", ""), link.get("status", ""), link.get("notes", ""), link.get("generation_model", ""), " ".join(link.get("tags", []))]).lower()
        if query and query not in haystack:
            continue
        results.append({"type": "asset memory", "title": link.get("filename", "Linked Asset"), "detail": normalize_generation_status(link.get("status")), "url": f"/influencers/{link.get('influencer', '').lower()}/assets"})
    for export in load_export_records():
        if influencer_filter and export.get("influencer") != influencer_filter:
            continue
        haystack = " ".join([export.get("destination_platform", ""), export.get("status", ""), export.get("notes", ""), export.get("asset_path", "")]).lower()
        if query and query not in haystack:
            continue
        results.append({"type": "export", "title": export.get("destination_platform", "Export"), "detail": export.get("status", "scheduled"), "url": "/production#exports"})
    for entry in load_calendar_entries():
        if influencer_filter and entry.get("influencer") != influencer_filter:
            continue
        haystack = " ".join([entry.get("title", ""), entry.get("platform", ""), entry.get("status", ""), entry.get("notes", ""), " ".join(entry.get("tags", []))]).lower()
        if query and query not in haystack:
            continue
        results.append({"type": "calendar", "title": entry.get("title", "Calendar Item"), "detail": entry.get("scheduled_date", ""), "url": "/production#calendar"})
    for model in load_ai_model_registry():
        haystack = " ".join([model.get("name", ""), model.get("provider", ""), model.get("type", ""), model.get("connection_state", ""), " ".join(model.get("tags", [])), " ".join(model.get("capabilities", []))]).lower()
        if query and query not in haystack:
            continue
        results.append({"type": "ai model", "title": model.get("name", "AI Model"), "detail": model.get("provider", ""), "url": "/ai#models"})
    for job in load_ai_generation_queue():
        if influencer_filter and job.get("influencer") != influencer_filter:
            continue
        haystack = " ".join([job.get("model_name", ""), job.get("provider", ""), job.get("capability", ""), job.get("status", ""), job.get("prompt_text", "")]).lower()
        if query and query not in haystack:
            continue
        results.append({"type": "ai queue", "title": job.get("model_name", "Generation Job"), "detail": job.get("status", "queued"), "url": "/ai#queue"})
    for action in load_ai_memory().get("recent_actions", []):
        if influencer_filter and action.get("influencer") != influencer_filter:
            continue
        haystack = " ".join([action.get("type", ""), action.get("action", ""), str(action.get("result", ""))]).lower()
        if query and query not in haystack:
            continue
        results.append({"type": "ai action", "title": action.get("action", "AI Action"), "detail": action.get("type", ""), "url": "/ai#history"})
    return {"query": q, "total": len(results[:80]), "items": results[:80]}


@app.get("/api/settings")
def settings_api() -> dict:
    return load_settings()


@app.patch("/api/settings")
def update_settings(payload: SettingsUpdate) -> dict:
    settings = {
        "theme": payload.theme,
        "compact_mode": payload.compact_mode,
        "autoscan_assets": payload.autoscan_assets,
        "backup_note": payload.backup_note.strip(),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    }
    save_settings(settings)
    return settings


@app.get("/api/settings/export")
def export_settings_bundle() -> dict:
    bundle = {}
    for filename, path in database_files().items():
        if not path.exists():
            continue
        try:
            bundle[filename] = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            bundle[filename] = None
    return {"exported_at": datetime.now().isoformat(timespec="seconds"), "files": bundle}


@app.post("/api/settings/backup")
def create_backup() -> dict:
    return backup_database("manual")


@app.get("/api/settings/backups")
def settings_backups() -> dict:
    snapshots = list_backup_snapshots()
    return {"total": len(snapshots), "items": snapshots}


@app.post("/api/settings/backups/latest/restore")
def restore_latest_backup() -> dict:
    snapshots = list_backup_snapshots()
    if not snapshots:
        raise HTTPException(status_code=404, detail="No backup snapshots available")
    return restore_backup_snapshot(snapshots[0]["backup_id"])


@app.post("/api/settings/backups/{backup_id}/restore")
def restore_backup(backup_id: str) -> dict:
    return restore_backup_snapshot(backup_id)


@app.post("/api/settings/restore")
def restore_settings_bundle(payload: RestorePayload) -> dict:
    backup = backup_database("pre-restore")
    restored: list[str] = []
    known_files = database_files()
    for filename, value in payload.files.items():
        path = known_files.get(filename)
        if path is None:
            continue
        if isinstance(value, list):
            write_json(path, value)
        elif isinstance(value, dict):
            write_dict_json(path, value)
        else:
            continue
        restored.append(filename)
    return {"restored": restored, "backup": backup}

@app.get("/api/summary")
def summary() -> dict:
    tasks = load_tasks()
    metadata = load_metadata()
    daily_tasks = daily_tasks_for_day(load_daily_tasks(), date.today())
    return {
        "root": str(ROOT),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "guardrails": [
            "No automated posting",
            "No creative replacement",
            "Local workflow support only",
        ],
        "tasks": task_counts(tasks),
        "metadata": metadata_counts(metadata),
        "daily_tasks": daily_task_counts(daily_tasks),
        "global_folders": {
            folder: count_files(ROOT / folder)
            for folder in GLOBAL_TRACKED_FOLDERS
        },
        "influencers": [influencer_summary(name, tasks, metadata) for name in INFLUENCERS],
    }


@app.get("/api/system-status")
def system_status() -> dict:
    assets = load_assets()
    today_tasks = daily_tasks_for_day(load_daily_tasks(), date.today())
    completed_today = sum(1 for task in today_tasks if task.get("status") == "done")
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "items": [
            watcher_status(),
            ollama_status(),
            api_status(),
            status_item("Total Assets", "metric", "Records in assets.json", len(assets)),
            status_item("Completed Today", "metric", "Daily tasks marked done", completed_today),
        ],
    }


@app.post("/api/open-folder/{folder_key}")
def open_folder(folder_key: str) -> dict:
    folder = safe_folder_shortcut(folder_key)
    if not hasattr(os, "startfile"):
        raise HTTPException(status_code=501, detail="Folder opening is only available on Windows")
    try:
        os.startfile(str(folder))  # type: ignore[attr-defined]
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Unable to open folder") from exc
    return {
        "opened": True,
        "folder": folder_key,
        "path": str(folder),
    }


@app.get("/api/tasks")
def list_tasks() -> list[dict]:
    return load_tasks()


@app.post("/api/tasks", status_code=201)
def create_task(task: TaskCreate) -> dict:
    tasks = load_tasks()
    now = datetime.now().isoformat(timespec="seconds")
    item = {
        "id": uuid4().hex,
        "title": task.title.strip(),
        "influencer": normalize_influencer(task.influencer),
        "category": task.category.strip() or "workflow",
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "notes": task.notes.strip(),
        "status": "open",
        "created_at": now,
        "updated_at": now,
    }
    tasks.append(item)
    save_tasks(tasks)
    return item


@app.patch("/api/tasks/{task_id}/done")
def mark_task_done(task_id: str) -> dict:
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = "done"
            task["updated_at"] = datetime.now().isoformat(timespec="seconds")
            save_tasks(tasks)
            return task
    raise HTTPException(status_code=404, detail="Task not found")



@app.get("/api/daily-tasks")
def list_daily_tasks(day: date | None = None) -> dict:
    target_day = day or date.today()
    items = daily_tasks_for_day(load_daily_tasks(), target_day)
    return {
        "day": target_day.isoformat(),
        "counts": daily_task_counts(items),
        "items": items,
    }


@app.post("/api/daily-tasks", status_code=201)
def create_daily_task(payload: DailyTaskCreate) -> dict:
    tasks = load_daily_tasks()
    now = datetime.now().isoformat(timespec="seconds")
    target_day = payload.day or date.today()
    item = {
        "id": uuid4().hex,
        "day": target_day.isoformat(),
        "title": payload.title.strip(),
        "influencer": normalize_influencer(payload.influencer),
        "category": payload.category.strip() or "daily",
        "priority": payload.priority,
        "notes": payload.notes.strip(),
        "status": "open",
        "created_at": now,
        "updated_at": now,
    }
    tasks.append(item)
    save_daily_tasks(tasks)
    return item


@app.patch("/api/daily-tasks/{daily_task_id}")
def update_daily_task(daily_task_id: str, payload: DailyTaskUpdate) -> dict:
    tasks = load_daily_tasks()
    for task in tasks:
        if task["id"] != daily_task_id:
            continue
        changes = model_values(payload)
        if "influencer" in changes:
            changes["influencer"] = normalize_influencer(changes["influencer"])
        if "day" in changes and changes["day"] is not None:
            changes["day"] = changes["day"].isoformat()
        for key, value in changes.items():
            if isinstance(value, str):
                value = value.strip()
            task[key] = value
        task["updated_at"] = datetime.now().isoformat(timespec="seconds")
        save_daily_tasks(tasks)
        return task
    raise HTTPException(status_code=404, detail="Daily task not found")


@app.patch("/api/daily-tasks/{daily_task_id}/done")
def mark_daily_task_done(daily_task_id: str) -> dict:
    tasks = load_daily_tasks()
    for task in tasks:
        if task["id"] == daily_task_id:
            task["status"] = "done"
            task["updated_at"] = datetime.now().isoformat(timespec="seconds")
            save_daily_tasks(tasks)
            return task
    raise HTTPException(status_code=404, detail="Daily task not found")


# @app.get("/api/assets")
# def list_assets() -> list[dict]:
#     records = load_assets()
#     records.sort(key=lambda record: record.get("timestamp", ""), reverse=True)
#     return records


@app.post("/api/assets/scan")
def scan_assets() -> dict:
    return scan_asset_log()

@app.get("/api/metadata")
def list_metadata() -> list[dict]:
    records = load_metadata()
    records.sort(key=lambda record: record.get("updated_at", ""), reverse=True)
    return records


@app.post("/api/metadata", status_code=201)
def create_metadata(payload: MetadataCreate) -> dict:
    records = load_metadata()
    relative_path = safe_relative_path(payload.path)
    path_key = str(relative_path)
    if any(record["path"] == path_key for record in records):
        raise HTTPException(status_code=409, detail="Metadata already exists for this path")
    now = datetime.now().isoformat(timespec="seconds")
    item = {
        "id": uuid4().hex,
        "path": path_key,
        "name": relative_path.name,
        "influencer": normalize_influencer(payload.influencer) or infer_influencer(relative_path),
        "asset_type": (payload.asset_type or infer_asset_type(relative_path)).strip() or "asset",
        "status": payload.status,
        "tags": normalize_tags(payload.tags),
        "notes": payload.notes.strip(),
        "source_prompt": payload.source_prompt.strip(),
        "project": payload.project.strip(),
        "detected_at": now,
        "created_at": now,
        "updated_at": now,
        **file_snapshot(relative_path),
    }
    records.append(item)
    save_metadata(records)
    return item


@app.patch("/api/metadata/{metadata_id}")
def update_metadata(metadata_id: str, payload: MetadataUpdate) -> dict:
    records = load_metadata()
    for record in records:
        if record["id"] != metadata_id:
            continue
        changes = model_values(payload)
        if "influencer" in changes:
            changes["influencer"] = normalize_influencer(changes["influencer"])
        if "tags" in changes:
            changes["tags"] = normalize_tags(changes["tags"])
        for key, value in changes.items():
            if isinstance(value, str):
                value = value.strip()
            record[key] = value
        record.update(file_snapshot(Path(record["path"])))
        record["updated_at"] = datetime.now().isoformat(timespec="seconds")
        save_metadata(records)
        return record
    raise HTTPException(status_code=404, detail="Metadata record not found")


@app.post("/api/metadata/scan")
def scan_metadata() -> dict:
    return scan_metadata_records()
@app.post("/api/ai/prompt")
def ai_prompt(payload: dict):
    prompt = payload.get("prompt", "").strip()

    if not prompt:
        return {"success": False, "error": "Prompt required"}

    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "llama3.2:3b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        data = response.json()

        return {
            "success": True,
            "response": data.get("response", "")
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
@app.post("/api/ai/prompt")
@app.post("/api/ai/gianna/generate")
async def generate_gianna_content(payload: dict):

    user_prompt = payload.get("prompt", "")

    gianna_memory = load_gianna_memory()

    system_prompt = f"""
You are Creator OS AI.

You are generating content for Gianna.

IDENTITY:
{gianna_memory['identity']}

PERSONALITY:
{gianna_memory['personality']}

STORYLINE:
{gianna_memory['storyline']}

CONTENT CATEGORIES:
{gianna_memory['categories']}

REEL STRATEGY:
{gianna_memory['reels']}

CAPTION STYLES:
{gianna_memory['captions']}

USER REQUEST:
{user_prompt}

Generate:
1. Reel Idea
2. Image Concept
3. Caption
4. Posting Recommendation
5. Fanvue Variation

Keep outputs cinematic, luxurious, emotionally engaging, and identity consistent.
"""

    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "qwen2.5:1.5b",
                "prompt": system_prompt,
                "stream": False
            },
            timeout=120
        )

        data = response.json()

        return {
            "success": True,
            "response": data.get("response", "")
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
def ai_prompt(payload: dict):

    prompt = payload.get("prompt", "").strip()

    if not prompt:
        return {
            "success": False,
            "error": "Prompt required"
        }

    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "llama3.2:3b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        data = response.json()

        return {
            "success": True,
            "response": data.get("response", "")
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "llama3.2:3b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        if response.status_code != 200:
            return {
                "success": False,
                "error": f"Ollama returned {response.status_code}"
            }

        data = response.json()

        return {
            "success": True,
            "response": data.get("response", "")
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
    @app.get("/api/assets/recent")
    def recent_assets():

        database = Path(r"C:\AI_Influencer_OS\database\assets.json")

        if not database.exists():
            return JSONResponse(content=[])

        try:
            data = json.loads(database.read_text())

            recent = data[-20:]

            recent.reverse()

            return JSONResponse(content=recent)

        except Exception as e:

            return JSONResponse(content={
                "error": str(e)
            })