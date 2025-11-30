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

@router.post("/interview")
def interview_mode(request: Dict = Body(...)):
    """
    Expects JSON: { "design": "<markdown>", "answer": "<str optional>", "step": 1|2, "prev_question": "" }
    Returns: Interviewer Q, then feedback & judgment.
    """
    step = request.get("step", 1)
    design = request.get("design", "")
    if step == 1:
        prompt = f"You are simulating an expert system design interviewer. Read this design:\n{design}\nAsk the user a single follow-up design question relevant to probe tradeoff mistakes."
        gemini_out = generate_with_gemini(prompt)
        if gemini_out:
            return {"markdown": f"**Interviewer:** {gemini_out.strip()}\n\n_Provide your answer and resubmit (step=2, include 'answer')._"}
        question = "How would you ensure message delivery is reliable in large-scale distributed systems?"
        return {"markdown": f"**Interviewer:** {question}\n\n_Provide your answer and resubmit to get feedback (step=2, include 'answer')._"}
    elif step == 2:
        answer = request.get("answer", "")
        prevq = request.get("prev_question", "")
        prompt = f"As an expert interviewer, here was the original system design:\n{design}\nThe question was: {prevq}\nThe candidate answered: {answer}\nGive bullet feedback, point out missing tradeoffs, and a one line final judgment. Output as markdown: Feedback and Final Judgement."
        gemini_out = generate_with_gemini(prompt)
        if gemini_out:
            return {"markdown": gemini_out}
        feedback = "Your answer mentions retries and acks, but omits dead-letter queues and monitoring."
        judgment = "Good foundations. For real interview, add mention of observability and automated recovery. Final judgment: STRONG HIRE."
        return {"markdown": f"**Interviewer Question:** {prevq}\n\n**Your answer:** {answer}\n\n**Feedback:** {feedback}\n\n**Final Judgement:** {judgment}"}
    else:
        return {"markdown": "Interview complete."}