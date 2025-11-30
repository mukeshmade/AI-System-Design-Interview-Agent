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

@router.post("/compare")
def compare_designs(request: Dict = Body(...)):
    """
    Expects JSON: { "designA": "<markdown A>", "designB": "<markdown B>" }
    Returns: Markdown comparison.
    """
    a = request.get("designA", "")[:3000]
    b = request.get("designB", "")[:3000]
    prompt = "Compare the following two system designs. Output component-by-component analysis, performance, cost vs latency vs complexity, table ratings, and a 1-2 sentence best choice summary as markdown with tables/sections.\n\nDesign A:\n"+a+"\n\nDesign B:\n"+b
    gemini_out = generate_with_gemini(prompt)
    if gemini_out:
        return {"markdown": gemini_out}
    example_md = f"""# Design Comparison

## Component by Component
| Component      | Design A         | Design B        |
|----------------|------------------|-----------------|
| Database       | MongoDB          | Postgres        |
| Broker         | Kafka            | RabbitMQ        |
| Caching        | Redis            | Memcached       |
| Auth           | OAuth            | JWT             |

## Performance
Design A: Higher write throughput, eventual consistency.
Design B: Stronger consistency, lower throughput.

## Cost vs Latency vs Complexity
| Factor     | A (1-10) | B (1-10) |
|------------|----------|----------|
| Cost       | 7        | 6        |
| Latency    | 8        | 7        |
| Complexity | 6        | 8        |

## Best Choice Summary
For read-heavy social apps, Design A excels.
For banking/fintech, Design B offers stronger guarantees.

---
*Comparison by AI System Design Interview Agent*
"""
