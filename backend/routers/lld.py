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

@router.post("/lld")
def lld_mode(request: Dict = Body(...)):
    """
    Expects JSON: { "design": "<markdown/system>" }
    Returns: dict with class diagram + sequence diagram in Mermaid format and summary in markdown.
    """
    design = request.get("design", "")[:6000]
    # ask Gemini for class diag, seq diag, and summary, all as markdown with code blocks
    prompt = (f"Given this system design:\n{design}\n"
        "Generate:\n"
        "1. A Mermaid class diagram enclosed in ```mermaid ... ```\n"
        "2. A Mermaid sequence diagram in ```mermaid ... ```\n"
        "3. A markdown summary block (max 4 lines) for these diagrams."
    )
    gemini_out = generate_with_gemini(prompt)
    if gemini_out:
        import re
        # Extract diagrams by regex
        class_diag = ""
        seq_diag = ""
        summary = ""
        # get class diagram code block
        m1 = re.search(r"```mermaid(.*?)```", gemini_out, re.DOTALL)
        if m1:
            class_diag = "```mermaid" + m1.group(1) + "```"
        m2 = re.search(r"sequenceDiagram(.*?)(```|$)", gemini_out, re.DOTALL)
        if m2:
            seq_diag = "```mermaid\nsequenceDiagram" + m2.group(1)
            if not seq_diag.endswith("```"):
                seq_diag = seq_diag.rstrip() + "\n```"
        # everything else: summary
        if "summary" in gemini_out.lower():
            summary = gemini_out.split("summary",1)[-1].strip()
        return {
            "class_diagram": class_diag or "",
            "sequence_diagram": seq_diag or "",
            "summary": summary or ""
        }
    # fallback
    class_diag = """```mermaid
classDiagram
    User "1" -- "*" Message
    User : id
    User : name
    User : login()
    Message : id
    Message : sender
    Message : receiver
    Message : send()
```
"""
    seq_diag = """```mermaid
sequenceDiagram
    User->>API: sendMessage()
    API->>MessageService: validate & persist
    MessageService-->>DB: store message
    MessageService-->>Queue: enqueue event
    Queue-->>Worker: process send event
    Worker-->>User: deliver
```
"""
    summary = "LLD covers User and Message classes, DB schema, and message flow. Sequence shows sending pipeline."
    return {"class_diagram": class_diag, "sequence_diagram": seq_diag, "summary": summary}
