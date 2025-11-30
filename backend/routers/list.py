from fastapi import APIRouter
import os
import json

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

@router.get("/list")
def list_designs():
    """
    Returns JSON: [ { "title": "...", "markdown": "...", "timestamp": ... }, ... ]
    """
    return load_designs()
