"""Content Execution System API Routes for Creator OS Dashboard"""

from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, HTTPException
from typing import Optional
import json

# Paths
ROOT = Path(r"C:\Users\AI_Influencer_OS")
DATABASE_DIR = ROOT / "database"
PROMPT_TEMPLATES_FILE = DATABASE_DIR / "prompt_templates.json"
CAPTION_LIBRARY_FILE = DATABASE_DIR / "caption_library.json"
CONTENT_QUEUE_FILE = DATABASE_DIR / "content_queue.json"
HASHTAG_LIBRARY_FILE = DATABASE_DIR / "hashtag_library.json"


def load_json_file(file_path: Path) -> dict:
    """Load JSON file with error handling"""
    try:
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return {}


def save_json_file(file_path: Path, data: dict) -> bool:
    """Save JSON file with error handling"""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving {file_path}: {e}")
        return False


def register_content_execution_routes(app: FastAPI):
    """Register all content execution system routes"""

    # Prompt Templates API
    @app.get("/api/content/prompt-templates")
    def get_prompt_templates(influencer: Optional[str] = None, category: Optional[str] = None):
        data = load_json_file(PROMPT_TEMPLATES_FILE)
        templates = data.get("templates", [])
        
        if influencer:
            templates = [t for t in templates if t.get("influencer") == influencer]
        if category:
            templates = [t for t in templates if t.get("category") == category]
        
        return {
            "templates": templates,
            "categories": data.get("categories", []),
            "influencers": data.get("influencers", [])
        }

    @app.post("/api/content/prompt-templates")
    def create_prompt_template(template: dict):
        data = load_json_file(PROMPT_TEMPLATES_FILE)
        templates = data.get("templates", [])
        
        template_id = f"template_{len(templates) + 1:03d}"
        now = datetime.now().isoformat()
        
        new_template = {
            "id": template_id,
            "name": template.get("name", ""),
            "category": template.get("category", ""),
            "influencer": template.get("influencer", ""),
            "template": template.get("template", ""),
            "variables": template.get("variables", []),
            "created_at": now,
            "updated_at": now
        }
        
        templates.append(new_template)
        data["templates"] = templates
        
        if save_json_file(PROMPT_TEMPLATES_FILE, data):
            return {"success": True, "template": new_template}
        return {"success": False, "error": "Failed to save template"}

    @app.put("/api/content/prompt-templates/{template_id}")
    def update_prompt_template(template_id: str, template: dict):
        data = load_json_file(PROMPT_TEMPLATES_FILE)
        templates = data.get("templates", [])
        
        for i, t in enumerate(templates):
            if t.get("id") == template_id:
                t.update(template)
                t["updated_at"] = datetime.now().isoformat()
                data["templates"] = templates
                
                if save_json_file(PROMPT_TEMPLATES_FILE, data):
                    return {"success": True, "template": t}
                return {"success": False, "error": "Failed to update template"}
        
        return {"success": False, "error": "Template not found"}

    @app.delete("/api/content/prompt-templates/{template_id}")
    def delete_prompt_template(template_id: str):
        data = load_json_file(PROMPT_TEMPLATES_FILE)
        templates = data.get("templates", [])
        
        filtered_templates = [t for t in templates if t.get("id") != template_id]
        
        if len(filtered_templates) < len(templates):
            data["templates"] = filtered_templates
            if save_json_file(PROMPT_TEMPLATES_FILE, data):
                return {"success": True}
        
        return {"success": False, "error": "Template not found"}

    # Caption Library API
    @app.get("/api/content/captions")
    def get_captions(influencer: Optional[str] = None, category: Optional[str] = None, type: Optional[str] = None):
        data = load_json_file(CAPTION_LIBRARY_FILE)
        captions = data.get("captions", [])
        
        if influencer:
            captions = [c for c in captions if c.get("influencer") == influencer]
        if category:
            captions = [c for c in captions if c.get("category") == category]
        if type:
            captions = [c for c in captions if c.get("type") == type]
        
        return {
            "captions": captions,
            "types": data.get("types", []),
            "categories": data.get("categories", []),
            "influencers": data.get("influencers", []),
            "emoji_styles": data.get("emoji_styles", [])
        }

    @app.post("/api/content/captions")
    def create_caption(caption: dict):
        data = load_json_file(CAPTION_LIBRARY_FILE)
        captions = data.get("captions", [])
        
        caption_id = f"caption_{len(captions) + 1:03d}"
        now = datetime.now().isoformat()
        
        new_caption = {
            "id": caption_id,
            "type": caption.get("type", ""),
            "category": caption.get("category", ""),
            "influencer": caption.get("influencer", ""),
            "text": caption.get("text", ""),
            "hashtags": caption.get("hashtags", []),
            "emojis": caption.get("emojis", []),
            "created_at": now,
            "updated_at": now
        }
        
        captions.append(new_caption)
        data["captions"] = captions
        
        if save_json_file(CAPTION_LIBRARY_FILE, data):
            return {"success": True, "caption": new_caption}
        return {"success": False, "error": "Failed to save caption"}

    # Content Queue API
    @app.get("/api/content/queue")
    def get_content_queue(status: Optional[str] = None, type: Optional[str] = None, influencer: Optional[str] = None):
        data = load_json_file(CONTENT_QUEUE_FILE)
        queue = data.get("queue", [])
        
        if status:
            queue = [item for item in queue if item.get("status") == status]
        if type:
            queue = [item for item in queue if item.get("type") == type]
        if influencer:
            queue = [item for item in queue if item.get("influencer") == influencer]
        
        return {
            "queue": queue,
            "statuses": data.get("statuses", []),
            "types": data.get("types", []),
            "categories": data.get("categories", []),
            "influencers": data.get("influencers", [])
        }

    @app.post("/api/content/queue")
    def create_queue_item(item: dict):
        data = load_json_file(CONTENT_QUEUE_FILE)
        queue = data.get("queue", [])
        
        item_id = f"queue_{len(queue) + 1:03d}"
        now = datetime.now().isoformat()
        
        new_item = {
            "id": item_id,
            "type": item.get("type", ""),
            "status": "pending",
            "influencer": item.get("influencer", ""),
            "category": item.get("category", ""),
            "prompt": item.get("prompt", ""),
            "generated_content": None,
            "created_at": now,
            "updated_at": now,
            "scheduled_for": item.get("scheduled_for"),
            "exported_at": None,
            "error": None
        }
        
        queue.append(new_item)
        data["queue"] = queue
        
        if save_json_file(CONTENT_QUEUE_FILE, data):
            return {"success": True, "item": new_item}
        return {"success": False, "error": "Failed to save queue item"}

    @app.put("/api/content/queue/{item_id}")
    def update_queue_item(item_id: str, updates: dict):
        data = load_json_file(CONTENT_QUEUE_FILE)
        queue = data.get("queue", [])
        
        for i, item in enumerate(queue):
            if item.get("id") == item_id:
                item.update(updates)
                item["updated_at"] = datetime.now().isoformat()
                data["queue"] = queue
                
                if save_json_file(CONTENT_QUEUE_FILE, data):
                    return {"success": True, "item": item}
                return {"success": False, "error": "Failed to update queue item"}
        
        return {"success": False, "error": "Queue item not found"}

    @app.delete("/api/content/queue/{item_id}")
    def delete_queue_item(item_id: str):
        data = load_json_file(CONTENT_QUEUE_FILE)
        queue = data.get("queue", [])
        
        filtered_queue = [item for item in queue if item.get("id") != item_id]
        
        if len(filtered_queue) < len(queue):
            data["queue"] = filtered_queue
            if save_json_file(CONTENT_QUEUE_FILE, data):
                return {"success": True}
        
        return {"success": False, "error": "Queue item not found"}

    # Hashtag Library API
    @app.get("/api/content/hashtags")
    def get_hashtags(influencer: Optional[str] = None, category: Optional[str] = None):
        data = load_json_file(HASHTAG_LIBRARY_FILE)
        packs = data.get("packs", [])
        
        if influencer:
            packs = [p for p in packs if p.get("influencer") == influencer]
        if category:
            packs = [p for p in packs if p.get("category") == category]
        
        return {
            "packs": packs,
            "categories": data.get("categories", []),
            "influencers": data.get("influencers", [])
        }

    # Content Generation API
    @app.post("/api/content/generate")
    def generate_content(request: dict):
        content_type = request.get("type", "")
        influencer = request.get("influencer", "")
        category = request.get("category", "")
        
        if not content_type or not influencer:
            return {"success": False, "error": "Type and influencer required"}
        
        ai_prompts = {
            "image_prompt": f"Generate a detailed AI image generation prompt for {influencer} in {category} style. Make it cinematic and professional.",
            "reel_prompt": f"Create a compelling video concept prompt for {influencer}'s {category} content. Include visual style, mood, and action.",
            "caption": f"Write an engaging Instagram caption for {influencer} in {category} niche. Include emojis and make it compelling.",
            "cta": f"Create a call-to-action caption for {influencer}'s {category} content that drives engagement and conversions.",
            "hashtag_pack": f"Generate 15 relevant hashtags for {influencer}'s {category} content. Include trending and niche-specific tags."
        }
        
        if content_type not in ai_prompts:
            return {"success": False, "error": "Invalid content type"}
        
        try:
            import requests
            response = requests.post(
                "http://127.0.0.1:11434/api/generate",
                json={
                    "model": "llama3.2:3b",
                    "prompt": ai_prompts[content_type],
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code != 200:
                return {"success": False, "error": f"Ollama returned {response.status_code}"}
            
            data = response.json()
            generated_content = data.get("response", "").strip()
            
            return {
                "success": True,
                "content": generated_content,
                "type": content_type,
                "influencer": influencer,
                "category": category
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}

    # Dashboard Metrics API
    @app.get("/api/content/metrics")
    def get_content_metrics():
        try:
            templates_data = load_json_file(PROMPT_TEMPLATES_FILE)
            captions_data = load_json_file(CAPTION_LIBRARY_FILE)
            queue_data = load_json_file(CONTENT_QUEUE_FILE)
            hashtags_data = load_json_file(HASHTAG_LIBRARY_FILE)
            
            from datetime import date
            today = date.today()
            queue_items = queue_data.get("queue", [])
            
            pending_count = len([item for item in queue_items if item.get("status") == "pending"])
            approved_count = len([item for item in queue_items if item.get("status") == "approved"])
            scheduled_count = len([item for item in queue_items if item.get("status") == "scheduled"])
            exported_count = len([item for item in queue_items if item.get("status") == "exported"])
            
            today_items = [item for item in queue_items if item.get("created_at", "").startswith(str(today))]
            prompts_today = len([item for item in today_items if item.get("type") in ["image_prompt", "reel_prompt"]])
            exports_today = len([item for item in today_items if item.get("status") == "exported"])
            
            template_count = len(templates_data.get("templates", []))
            caption_count = len(captions_data.get("captions", []))
            hashtag_pack_count = len(hashtags_data.get("packs", []))
            
            return {
                "prompts_generated_today": prompts_today,
                "exports_completed_today": exports_today,
                "pending_queue": pending_count,
                "approved_queue": approved_count,
                "scheduled_posts": scheduled_count,
                "total_exports": exported_count,
                "template_count": template_count,
                "caption_count": caption_count,
                "hashtag_pack_count": hashtag_pack_count,
                "total_queue_items": len(queue_items)
            }
            
        except Exception as e:
            return {"error": str(e)}
