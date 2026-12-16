# Khagan Hub — avtomatik kontent boti

Kiberxavfsizlik Telegram kanallariga **AI (Gemini)** yordamida kontent tayyorlab,
**sen tasdiqlaganingdan keyin** joylaydigan tizim. GitHub Actions'da bepul ishlaydi.

## Qanday ishlaydi
1. `generate.py` (kuniga 2 marta) — RSS + Gemini bilan draftlar yaratib,
   sening shaxsiy chatingga (DRAFTS_CHAT_ID) yuboradi.
2. Sen draftга **`ok`** deb javob bersang — joylanadi, **`no`** — o'chadi.
3. `publish.py` (har 30 daqiqada) — javoblaringni o'qib, tasdiqlanganlarni
   mos kanalga joylaydi.

## Secrets (Settings → Secrets and variables → Actions)
- `BOT_TOKEN` — @BotFather bergan token
- `GEMINI_API_KEY` — aistudio.google.com dan
- `DRAFTS_CHAT_ID` — sening Telegram ID raqamng (@userinfobot bersa)

## Sozlash
- `config.json` — kanal ID'lari, mavzular, `posts_per_run`, RSS manbalar.
- Jadval: `.github/workflows/*.yml` dagi `cron`.

## Lokal test
```bash
pip install -r requirements.txt
export BOT_TOKEN=... GEMINI_API_KEY=... DRAFTS_CHAT_ID=...
python generate.py   # draft yuboradi
python publish.py    # javoblarni tekshiradi
```
