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

@router.post("/diagram")
def generate_diagram(request: Dict = Body(...)):
    """
    Expects JSON: { "design": "<markdown system design>" }
    Returns: Mermaid diagram text.
    """
    design = request.get("design", "")[:6000]
    gemini_out = generate_with_gemini(f'Read the following architecture and generate ONLY a complete clean and professional system diagram in Mermaid markdown format, and nothing else. Enclose in triple backticks. Architecture: {design}')
    if gemini_out:
        # Extract first mermaid code block if present
        import re
        m = re.search(r"```mermaid(.*?)```", gemini_out, re.DOTALL)
        if m:
            return {"diagram": "graph TD" + m.group(1) if "graph TD" in m.group(1) else m.group(1)}
        return {"diagram": gemini_out.strip()}
    # fallback
    mermaid = """graph TD
    Client[Client/Web/Mobile]
    API[API Gateway]
    Auth[Auth Service]
    UserSvc[User Service]
    MsgSvc[Message Service]
    DB[(DB)]
    MQ[Queue]
    Cache[(Cache)]

    Client --> API
    API --> Auth
    API --> UserSvc
    API --> MsgSvc
    MsgSvc --> MQ
    MsgSvc --> Cache
    UserSvc --> DB
    MsgSvc --> DB
    MQ --> MsgSvc
    UserSvc --> Cache
    """

    return {"diagram": mermaid}
