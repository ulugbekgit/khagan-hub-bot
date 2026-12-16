"""Publisher: Drafts chatdagi javoblaringni o'qiydi va tasdiqlangan draftlarni
mos kanalga joylaydi. AI chaqirmaydi (bepul, yengil). Har 30 daqiqada ishlaydi."""
from common import (get_updates, load_config, load_state, save_state,
                    send_message)

APPROVE = {"ok", "ok✅", "✅", "ha", "+", "boladi", "bo'ladi", "yes", "post"}
REJECT = {"no", "yo'q", "yoq", "❌", "-", "yuq", "skip"}


def main():
    cfg = load_config()
    channels = cfg["channels"]
    state = load_state()
    pending = state.setdefault("pending", {})

    offset = state.get("last_update_id", 0) + 1
    updates = get_updates(offset)

    published = 0
    for u in updates:
        state["last_update_id"] = u["update_id"]
        msg = u.get("message")
        if not msg:
            continue
        reply = msg.get("reply_to_message")
        text = (msg.get("text") or "").strip().lower()
        if not reply:
            continue
        draft_id = str(reply.get("message_id"))
        if draft_id not in pending:
            continue

        item = pending[draft_id]
        ch = channels.get(item["channel"])
        if text in APPROVE and ch:
            res = send_message(ch["id"], item["text"])
            if res:
                published += 1
                send_message(msg["chat"]["id"], f"✅ Joylandi → {ch['name']}")
                del pending[draft_id]
        elif text in REJECT:
            send_message(msg["chat"]["id"], "❌ O'chirildi (joylanmadi)")
            del pending[draft_id]
        # boshqa matn -> e'tiborsiz (keyin qaror qilishing mumkin)

    save_state(state)
    print(f"Tayyor: {published} ta post joylandi. Navbatda: {len(pending)}")


if __name__ == "__main__":
    main()
