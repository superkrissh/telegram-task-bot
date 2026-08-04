# 📬 Task Update Telegram Bot

A personal Telegram bot that pings you **3 times a day** to log your task updates.

| Time | Session | Purpose |
|------|---------|---------|
| 🌅 10:00 AM IST | Morning | Plan your day |
| ☀️ 12:00 PM IST | Midday | Progress check |
| 🌙 08:00 PM IST | Evening | Day wrap-up |

---

## 🚀 Setup Guide

### Step 1 — Create your Telegram Bot

1. Open Telegram → search `@BotFather`
2. Send `/newbot`
3. Give it a name (e.g. `My Task Bot`) and a username (e.g. `bhavya_tasks_bot`)
4. Copy the **API token** it gives you

### Step 2 — Get your Chat ID

1. Search `@userinfobot` on Telegram → send `/start`
2. It replies with your **numeric Chat ID** (e.g. `987654321`)

### Step 3 — Configure environment

```bash
cp .env.example .env
nano .env   # fill in BOT_TOKEN and CHAT_ID
```

### Step 4 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5 — Run the bot

```bash
# Option A: Run directly (foreground)
python bot.py

# Option B: Run in background with nohup
nohup python bot.py > bot.log 2>&1 &

# Option C: Run as systemd service (recommended for VPS)
# See task-bot.service file
```

---

## 🤖 Bot Commands

| Command | Action |
|---------|--------|
| `/start` | Show bot info and your Chat ID |
| `/update` | Manually submit a task update anytime |
| `/log` | View all updates logged today |

---

## ☁️ Hosting Options (Free)

| Platform | Notes |
|----------|-------|
| **Railway.app** | Free tier, always-on, easy deploy |
| **Render.com** | Free web service (may sleep after 15 min idle) |
| **Your VPS** | Best for reliability — use systemd service |
| **Local PC** | Works if your PC stays on |

### Quick deploy to Railway:
1. Push this folder to a GitHub repo
2. Connect repo on [railway.app](https://railway.app)
3. Add `BOT_TOKEN` and `CHAT_ID` as environment variables
4. Deploy — done!

---

## 📁 File Structure

```
task_bot/
├── bot.py              ← Main bot code
├── requirements.txt    ← Python dependencies
├── .env.example        ← Config template
├── .env                ← Your actual config (don't commit!)
├── task-bot.service    ← Systemd service file (for VPS)
└── README.md           ← This file
```

---

## 💡 Customization

- **Change schedule times**: Edit the `hour=` values in `bot.py` → `main()` function
- **Change timezone**: Update `TIMEZONE` in `.env`
- **Add more sessions**: Duplicate a job entry and add a new key to `PROMPTS`
- **Persist logs**: Replace `task_log` list with SQLite for permanent storage
