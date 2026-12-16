"""Umumiy yordamchilar: Telegram API va holat (state) bilan ishlash."""
import json
import os
import pathlib
import time
import requests

ROOT = pathlib.Path(__file__).parent
STATE_PATH = ROOT / "state.json"
CONFIG_PATH = ROOT / "config.json"

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{BOT_TOKEN}"


def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def _drafts_chat_id():
    """Avval env (secret), bo'lmasa config.json dan oladi."""
    v = os.environ.get("DRAFTS_CHAT_ID", "").strip()
    if v:
        return v
    try:
        return str(load_config().get("drafts_chat_id", "")).strip()
    except Exception:  # noqa: BLE001
        return ""


DRAFTS_CHAT_ID = _drafts_chat_id()


def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"last_update_id": 0, "pending": {}, "recent_titles": {}, "seen_links": []}


def save_state(state):
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _post(method, payload, retries=3):
    for attempt in range(retries):
        try:
            r = requests.post(f"{API}/{method}", json=payload, timeout=30)
            data = r.json()
            if data.get("ok"):
                return data["result"]
            # 429 — rate limit: kuting
            if data.get("error_code") == 429:
                wait = data.get("parameters", {}).get("retry_after", 5)
                time.sleep(wait + 1)
                continue
            print(f"[telegram] {method} xato: {data}")
            return None
        except Exception as e:  # noqa: BLE001
            print(f"[telegram] {method} istisno: {e}")
            time.sleep(3)
    return None


def send_message(chat_id, text):
    return _post("sendMessage", {"chat_id": chat_id, "text": text,
                                 "disable_web_page_preview": True})


def get_updates(offset):
    return _post("getUpdates", {"offset": offset, "timeout": 20,
                                "allowed_updates": ["message"]}) or []
