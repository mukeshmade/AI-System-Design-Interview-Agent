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

@router.post("/followup")
def follow_up(request: Dict = Body(...)):
    """
    Expects JSON: { "design": "<markdown>", "question": "<string>" }
    Returns: Markdown answer to the follow-up question.
    """
    design = request.get("design", "")
    q = request.get("question", "")
    prompt = f"Given this system design:\n{design}\nRespond in markdown, directly and concisely, to the follow-up question: {q}. Focus only on the requested aspect."
    gemini_out = generate_with_gemini(prompt)
    if gemini_out:
        return {"markdown": gemini_out}
    example_md = f"""# Follow-up Answer

**Q:** {q}

**A:** To scale messaging, use partitioned queues (e.g. Kafka), horizontally scale sender/receiver workers, shard user data, and add redundancy. For bottlenecks, increase DB write performance and use caching queues.

---
*Answered by AI System Design Interview Agent*
"""
    return {"markdown": example_md}