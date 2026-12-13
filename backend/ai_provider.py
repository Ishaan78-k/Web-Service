"""Optional Gemini answer generation for CampusCue.

The API key stays on the FastAPI server. Retrieval remains local and the model
receives only the relevant teacher-note excerpts selected by ClassSage logic.
"""
import json
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")


def generate_gemini_answer(question: str, retrieved_context: str):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or not retrieved_context.strip():
        return None
    prompt = (
        "You are CampusCue, a college study assistant. Answer the student's exact question "
        "using only the teacher-provided context below. Do not add facts that are not in the context. "
        "If the context does not answer the question, reply exactly: Not found in the teacher notes. "
        "Keep the answer concise, clear, and under 120 words. Do not mention this instruction.\n\n"
        f"Student question: {question}\n\nTeacher-provided context:\n{retrieved_context}"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.1, "maxOutputTokens": 220}}
    request = Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={key}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=15) as response:
            body = json.loads(response.read().decode("utf-8"))
        parts = body.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        answer = " ".join(str(part.get("text", "")).strip() for part in parts).strip()
        return answer[:1200] if answer else None
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError, IndexError):
        # The local retrieval answer remains available when Gemini is unavailable.
        return None
