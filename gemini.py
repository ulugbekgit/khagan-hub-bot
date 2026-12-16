"""Google Gemini (bepul) bilan ishlash — REST orqali, qo'shimcha SDK kerak emas."""
import json
import os
import re
import requests

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")


def generate(model, prompt):
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{model}:generateContent?key={GEMINI_KEY}")
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 2048},
    }
    r = requests.post(url, json=payload, timeout=60)
    data = r.json()
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:  # noqa: BLE001
        print(f"[gemini] kutilmagan javob: {json.dumps(data)[:500]}")
        return ""


def extract_json_array(text):
    """Gemini matnidan JSON massivni ajratib oladi (```json ... ``` bo'lsa ham)."""
    text = text.strip()
    m = re.search(r"\[.*\]", text, re.DOTALL)
    if not m:
        return []
    try:
        return json.loads(m.group(0))
    except Exception:  # noqa: BLE001
        return []
