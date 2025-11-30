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

def parse_scores(text):
    # Parse Gemini's markdown (if available) into scores dict; Fallback to demo output if parse fails
    import re
    scores = {}
    for aspect in ["scalability", "reliability", "performance", "complexity", "cost"]:
        m = re.search(aspect + r".*?(\d+)/10.*?-(.*)", text, re.IGNORECASE)
        if m:
            scores[aspect] = {"score": int(m.group(1)), "reason": m.group(2).strip()}
    return scores if scores else None

@router.post("/scoring")
def score_design(request: Dict = Body(...)):
    """
    Expects JSON: { "design": "<markdown>" }
    Returns: dict with score breakdown and reasoning.
    """
    design = request.get("design", "")[:6000]
    prompt = ("Score the following system design on a scale of 1–10 for each factor: Scalability, Reliability, Performance, Complexity, Cost. For each, give the score and a one-sentence reason. Format as markdown, ratable table, or yaml block.\n\nDesign:\n" + design)
    gemini_out = generate_with_gemini(prompt)
    if gemini_out:
        scores = parse_scores(gemini_out)
        if scores:
            return {"scores": scores}
        # fallback if Gemini returns a list or yaml
        return {"raw": gemini_out}
    # demo
    scores = {
        "scalability": {"score": 8, "reason": "Horizontally scalable services, partitioned DB."},
        "reliability": {"score": 7, "reason": "Failover for DB, some SPOF remain."},
        "performance": {"score": 9, "reason": "Use of cache and async queues."},
        "complexity": {"score": 5, "reason": "Microservices, but extra ops needed."},
        "cost": {"score": 6, "reason": "Cloud infra, managed DB, scalable infra."}
    }
    return {"scores": scores}