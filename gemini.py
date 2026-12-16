"""AI 'miya': Groq (standart, bepul) yoki Gemini. config.json dagi 'provider' tanlaydi.
REST orqali — qo'shimcha SDK kerak emas."""
import json
import os
import re
import requests

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")


def generate(model, prompt, provider="groq"):
    provider = (provider or "groq").lower()
    if provider == "gemini":
        return _gemini(model, prompt)
    return _groq(model, prompt)


def _groq(model, prompt):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_KEY}"}
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.9,
        "max_tokens": 2048,
    }
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=60)
        data = r.json()
        return data["choices"][0]["message"]["content"]
    except Exception:  # noqa: BLE001
        print(f"[groq] kutilmagan javob: {json.dumps(data)[:600] if 'data' in dir() else '-'}")
        return ""


def _gemini(model, prompt):
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{model}:generateContent?key={GEMINI_KEY}")
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 2048},
    }
    try:
        r = requests.post(url, json=payload, timeout=60)
        data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:  # noqa: BLE001
        print(f"[gemini] kutilmagan javob: {json.dumps(data)[:600] if 'data' in dir() else '-'}")
        return ""


def extract_json_array(text):
    """AI matnidan JSON massivni ajratib oladi (```json ... ``` bo'lsa ham)."""
    text = (text or "").strip()
    m = re.search(r"\[.*\]", text, re.DOTALL)
    if not m:
        return []
    try:
        return json.loads(m.group(0))
    except Exception:  # noqa: BLE001
        return []
