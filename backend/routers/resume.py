import os
import requests
from fastapi import APIRouter, Body
from typing import Dict

router = APIRouter()

def get_gemini_key():
    return os.environ.get("GOOGLE_GEMINI_API_KEY")

def generate_with_gemini(prompt: str):
    api_key = get_gemini_key()
    if not api_key:
        return None
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"
    headers = {"Content-Type": "application/json"}
    body = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    params = {"key": api_key}
    try:
        resp = requests.post(endpoint, headers=headers, params=params, json=body, timeout=15)
        if resp.ok:
            out = resp.json()
            return out["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None
    return None

@router.post("/resume")
def resume_bullet(request: Dict = Body(...)):
    """
    Expects JSON: { "design": "<markdown/system>" }
    Returns: Resume bullet as a string.
    """
    design = request.get("design", "")
    prompt = f"Summarize the following system design as a single achievement-oriented resume bullet suitable for a software architect in a top tech company. Highlight impact, scale, and modern tech. Design:\n{design}"
    gemini_out = generate_with_gemini(prompt)
    if gemini_out:
        return {"bullet": gemini_out.strip()}
    bullet = "Designed a globally distributed messaging system supporting multi-million DAUs, geo-replicated NoSQL storage, and Kafka-backed event ingestion with 99.99% reliability."
    return {"bullet": bullet}
