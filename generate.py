"""Draft generatori: RSS + Gemini -> har kanal uchun postlar -> Drafts chatга yuboradi.
Kuniga bir necha marta (jadval bo'yicha) ishlaydi. Hech narsani kanalga JOYLAMAYDI —
faqat senga (DRAFTS_CHAT_ID) tasdiqlash uchun yuboradi."""
import feedparser

import gemini
from common import (DRAFTS_CHAT_ID, load_config, load_state, save_state,
                    send_message)


def fetch_news(feeds, limit=8):
    items = []
    for url in feeds:
        try:
            d = feedparser.parse(url)
            for e in d.entries[:limit]:
                items.append({"title": e.get("title", ""),
                              "link": e.get("link", ""),
                              "summary": e.get("summary", "")[:400]})
        except Exception as e:  # noqa: BLE001
            print(f"[rss] {url} xato: {e}")
    return items


def prompt_news(topic, items, n, recent):
    lines = "\n".join(f"- {it['title']}: {it['summary']}" for it in items)
    return f"""Sen o'zbek tilidagi kiberxavfsizlik kanali uchun muharrirsan.
Mavzu: {topic}

Quyidagi so'nggi yangiliklardan {n} ta eng muhimini tanlab, HAR biri uchun
qisqa (3-5 qator) o'zbekcha Telegram post yoz. Oddiy, tushunarli til.
Oxirida mos emoji va 1-2 hashtag. Sensatsiya emas, aniq faktga asoslan.

Yangiliklar:
{lines}

Bularni TAKRORLAMA (yaqinda chiqqan): {recent}

Faqat JSON massiv qaytar, boshqa hech narsa:
[{{"title":"qisqa sarlavha","text":"post to'liq matni"}}]"""


def prompt_lesson(topic, n, recent):
    return f"""Sen o'zbek tilidagi kiberxavfsizlik o'quv kanali uchun ustozsan.
Mavzu: {topic}

Shu mavzu bo'yicha {n} ta YANGI, amaliy o'quv posti yoz (har biri 4-8 qator).
Har post bitta aniq tushuncha/asbob/texnikani o'rgatsin, misol bilan.
Oddiy o'zbek til, mos emoji, 1-2 hashtag. Xavfli/zararli ko'rsatma berma —
faqat o'quv va ruxsat etilgan lab muhiti uchun. Kerak joyda ogohlantirish qo'sh.

Bu mavzularni TAKRORLAMA (yaqinda chiqgan): {recent}

Faqat JSON massiv qaytar, boshqa hech narsa:
[{{"title":"qisqa sarlavha","text":"post to'liq matni"}}]"""


def main():
    if not DRAFTS_CHAT_ID:
        print("XATO: DRAFTS_CHAT_ID yo'q. Secret/variable qo'shing.")
        return
    cfg = load_config()
    state = load_state()
    state.setdefault("pending", {})
    state.setdefault("recent_titles", {})
    state.setdefault("seen_links", [])

    n = cfg.get("posts_per_run", 2)
    models = [cfg["model"]] + cfg.get("fallback_models", [])
    provider = cfg.get("provider", "groq")
    news = fetch_news(cfg["news_feeds"]) if any(
        c["mode"] == "news" for c in cfg["channels"].values()) else []

    total = 0
    for key, ch in cfg["channels"].items():
        recent = state["recent_titles"].get(key, [])[-25:]
        if ch["mode"] == "news":
            fresh = [it for it in news if it["link"] not in state["seen_links"]]
            if not fresh:
                print(f"[{key}] yangi yangilik yo'q, o'tkazildi")
                continue
            prompt = prompt_news(ch["topic"], fresh, n, recent)
        else:
            prompt = prompt_lesson(ch["topic"], n, recent)

        posts = []
        for m in models:
            raw = gemini.generate(m, prompt, provider)
            posts = gemini.extract_json_array(raw)
            if posts:
                print(f"[{key}] model ishladi: {m}")
                break
            print(f"[{key}] model bermadi: {m}, keyingisiga o'taman")
        if not posts:
            print(f"[{key}] hech bir model post bermadi")
            continue

        for p in posts[:n]:
            title = (p.get("title") or "").strip()
            text = (p.get("text") or "").strip()
            if not text:
                continue
            draft = (f"🧩 DRAFT → {ch['name']}\n"
                     f"────────────\n{text}\n────────────\n"
                     f"✅ Joylash: shu xabarga 'ok' deb javob ber\n"
                     f"❌ O'chirish: 'no' deb javob ber")
            res = send_message(DRAFTS_CHAT_ID, draft)
            if res and "message_id" in res:
                state["pending"][str(res["message_id"])] = {"channel": key, "text": text}
                state["recent_titles"].setdefault(key, []).append(title)
                total += 1

        if ch["mode"] == "news":
            state["seen_links"].extend(it["link"] for it in fresh)
            state["seen_links"] = state["seen_links"][-300:]

    save_state(state)
    print(f"Tayyor: {total} ta draft yuborildi.")


if __name__ == "__main__":
    main()
