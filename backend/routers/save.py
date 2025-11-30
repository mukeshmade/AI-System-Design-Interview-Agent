from fastapi import APIRouter, Body
from typing import Dict
import os
import json
from datetime import datetime

router = APIRouter()
STORAGE_PATH = os.path.join(os.path.dirname(__file__), "..", "storage", "designs.json")

def load_designs():
    if not os.path.exists(STORAGE_PATH):
        return []
    with open(STORAGE_PATH, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception:
            return []

def save_designs(designs):
    with open(STORAGE_PATH, "w", encoding="utf-8") as f:
        json.dump(designs, f, indent=2, ensure_ascii=False)

@router.post("/save")
def save_design(request: Dict = Body(...)):
    """
    Expects JSON: {
      "title": "<str>",
      "markdown": "<str>",
      "timestamp": "<iso8601 optional>"
    }
    Stores design and returns { "success": true }
    """
    designs = load_designs()
    design = {
        "title": request.get("title", f"Design {len(designs)+1}"),
        "markdown": request.get("markdown", ""),
        "timestamp": request.get("timestamp") or datetime.utcnow().isoformat()
    }
    designs.append(design)
    save_designs(designs)
    return {"success": True}
