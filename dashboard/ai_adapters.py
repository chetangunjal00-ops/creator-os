from __future__ import annotations

import requests
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class AIProviderAdapter:
    provider: str
    capabilities: tuple[str, ...]
    hook_point: str
    notes: str

    def registry_summary(self, models: list[dict]) -> dict:
        provider_models = [model for model in models if model.get("provider") == self.provider]
        enabled = [model for model in provider_models if model.get("enabled")]
        online = [model for model in provider_models if model.get("connection_state") == "online"]
        return {
            "provider": self.provider,
            "hook_point": self.hook_point,
            "notes": self.notes,
            "capabilities": list(self.capabilities),
            "model_count": len(provider_models),
            "enabled_count": len(enabled),
            "online_count": len(online),
            "status": "online" if online else "offline",
            "last_checked": datetime.now().isoformat(timespec="seconds"),
        }


PROVIDER_ADAPTERS = (
    AIProviderAdapter("Ollama", ("text", "caption", "tagging"), "future_ollama_client", "Prepared for local LLM chat and tagging."),
    AIProviderAdapter("OpenClaw", ("text", "caption", "tagging"), "future_openclaw_client", "Prepared for local agent orchestration."),
)


def build_provider_summaries(models: list[dict]) -> list[dict]:
    return [adapter.registry_summary(models) for adapter in PROVIDER_ADAPTERS]


def provider_hook_points() -> list[dict]:
    return [
        {
            "provider": adapter.provider,
            "hook_point": adapter.hook_point,
            "capabilities": list(adapter.capabilities),
            "implemented": False,
        }
        for adapter in PROVIDER_ADAPTERS
    ]


def mock_prompt_response(action: str, payload: dict[str, Any]) -> dict:
    prompt = " ".join(str(payload.get("prompt", "")).split())
    style = str(payload.get("style_preset", "cinematic")).strip() or "cinematic"
    lighting = str(payload.get("lighting_preset", "soft contrast")).strip() or "soft contrast"
    camera = str(payload.get("camera_preset", "portrait lens")).strip() or "portrait lens"
    influencer = str(payload.get("influencer", "Creator")).strip() or "Creator"
    base = prompt or f"{influencer} concept with a premium creator software mood"

    system_prompt = f"""
You are Creator OS AI.

You generate premium AI influencer content prompts.

Influencer Identity Rules:

Gianna:
Luxury beauty influencer, tattoos, high-fashion aesthetics, cinematic femininity, premium editorial energy.

Fiona:
Dark feminine goth aesthetic, anime influence, alternative fashion, emotional atmosphere, mysterious visual storytelling.

Cressida:
Fitness discipline, luxury wellness, clean aesthetics, feminine athletic energy, premium lifestyle branding.

Influencer: {influencer}

Style: {style}
Lighting: {lighting}
Camera: {camera}

User Prompt:
{base}

Generate a premium cinematic response for the requested action.
"""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "gemma3:4b",
                "prompt": system_prompt,
                "stream": False
            },
            timeout=90
        )
        data = response.json()
        ai_text = data.get("response", "").strip()
        
        if action == "generate_variations":
            result = ai_text.split("\n")
        elif action == "expand_prompt":
            result = ai_text
        elif action == "clean_prompt":
            result = ai_text
        elif action == "convert_to_cinematic":
            result = ai_text
        else:
            result = ai_text
    except Exception as error:
        result = f"Ollama Error: {error}"
        
    return {
        "action": action,
        "result": result,
        "mock": False,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
    }


def mock_workflow_action(action: str, payload: dict[str, Any]) -> dict:
    context = " ".join(str(payload.get("context", "")).split())
    asset_path = str(payload.get("asset_path", "")).strip()
    subject = asset_path.rsplit("\\", 1)[-1].rsplit("/", 1)[-1] or context or "selected content"
    responses = {
        "auto_tag_asset": ["portrait", "creator", "review", "manual-check"],
        "suggest_caption": f"Manual caption draft for {subject}: polished, confident, and ready for creator review.",
        "suggest_hashtags": ["#creatorworkflow", "#aiproduction", "#contentstudio", "#visualstory"],
        "suggest_scheduling": "Suggested planning window: next open high-focus slot. User chooses final posting time manually.",
        "generate_title": f"{subject} Production Draft",
        "detect_content_category": "editorial lifestyle",
    }
    return {
        "action": action,
        "result": responses.get(action, "Mock action prepared."),
        "mock": True,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
    }
import json
from pathlib import Path

TASK_RUNTIME_PATH = Path("database/task_runtime.json")

def load_runtime_tasks():
    if not TASK_RUNTIME_PATH.exists():
        return []

    try:
        with open(TASK_RUNTIME_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except:
        return []

def save_runtime_tasks(tasks):
    with open(TASK_RUNTIME_PATH, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=2)

def create_runtime_task(task_type, payload):
    tasks = load_runtime_tasks()

    task = {
        "id": len(tasks) + 1,
        "type": task_type,
        "payload": payload,
        "status": "queued"
    }

    tasks.append(task)

    save_runtime_tasks(tasks)

    return task