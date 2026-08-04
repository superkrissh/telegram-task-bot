import os
import logging
from datetime import datetime
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
import pytz

# ── CONFIG ────────────────────────────────────────────────────────────────────
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
CHAT_ID   = os.environ.get("CHAT_ID",   "YOUR_CHAT_ID_HERE")   # your personal Telegram ID
TIMEZONE  = os.environ.get("TIMEZONE",  "Asia/Kolkata")         # IST by default

# ── LOGGING ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ── IN-MEMORY TASK LOG (persists until bot restart) ───────────────────────────
task_log: list[dict] = []          # [{time, session, text}, ...]
pending_session: dict[str, str] = {}  # chat_id → session label

# ── MESSAGES ──────────────────────────────────────────────────────────────────
PROMPTS = {
    "morning": (
        "🌅 *Good morning, Bhavya!*\n\n"
        "It's 10 AM — time to set the tone for the day.\n\n"
        "📝 *What tasks are you planning to tackle today?*\n"
        "_(Reply here and I'll log it for you)_"
    ),
    "midday": (
        "☀️ *Midday check-in!*\n\n"
        "It's 12 PM — let's see how the day is going.\n\n"
        "📊 *What have you accomplished so far? Any blockers?*\n"
        "_(Reply here and I'll log it)_"
    ),
    "evening": (
        "🌙 *Evening wrap-up!*\n\n"
        "It's 8 PM — time to close out the day.\n\n"
        "✅ *What did you get done today? How are you feeling about progress?*\n"
        "_(Reply here — great way to end the day with clarity)_"
    ),
}

# ── SCHEDULED SEND ────────────────────────────────────────────────────────────
async def send_prompt(context: ContextTypes.DEFAULT_TYPE, session: str):
    text = PROMPTS[session]
    pending_session[str(CHAT_ID)] = session
    await context.bot.send_message(
        chat_id=CHAT_ID,
        text=text,
        parse_mode="Markdown",
    )
    logger.info(f"Sent [{session}] prompt to {CHAT_ID}")


async def morning_job(context: ContextTypes.DEFAULT_TYPE):
    await send_prompt(context, "morning")

async def midday_job(context: ContextTypes.DEFAULT_TYPE):
    await send_prompt(context, "midday")

async def evening_job(context: ContextTypes.DEFAULT_TYPE):
    await send_prompt(context, "evening")


# ── COMMAND HANDLERS ──────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text(
        f"👋 *Task Update Bot is live!*\n\n"
        f"Your Chat ID: `{chat_id}`\n\n"
        f"📅 *Scheduled check-ins (IST):*\n"
        f"  🌅 10:00 AM — Morning planning\n"
        f"  ☀️ 12:00 PM — Midday check-in\n"
        f"  🌙 08:00 PM — Evening wrap-up\n\n"
        f"*Commands:*\n"
        f"/log — View today's task log\n"
        f"/update — Manually submit an update\n"
        f"/start — Show this message",
        parse_mode="Markdown",
    )

async def manual_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    pending_session[chat_id] = "manual"
    await update.message.reply_text(
        "📝 *Send me your task update:*",
        parse_mode="Markdown",
    )

async def view_log(update: Update, context: ContextTypes.DEFAULT_TYPE):
    today = datetime.now(pytz.timezone(TIMEZONE)).strftime("%Y-%m-%d")
    todays = [e for e in task_log if e["date"] == today]

    if not todays:
        await update.message.reply_text(
            "📭 No updates logged today yet.\n\nWaiting for your check-ins! 🙂"
        )
        return

    lines = [f"📋 *Task Log — {today}*\n"]
    for e in todays:
        session_icon = {"morning": "🌅", "midday": "☀️", "evening": "🌙", "manual": "📝"}.get(e["session"], "📌")
        lines.append(f"{session_icon} *{e['session'].title()}* ({e['time']})\n{e['text']}\n")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


# ── MESSAGE HANDLER (captures replies to prompts) ─────────────────────────────
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    text = update.message.text.strip()

    session = pending_session.pop(chat_id, None)

    tz = pytz.timezone(TIMEZONE)
    now = datetime.now(tz)

    entry = {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%I:%M %p"),
        "session": session or "unsolicited",
        "text": text,
    }
    task_log.append(entry)

    icon = {"morning": "🌅", "midday": "☀️", "evening": "🌙", "manual": "📝"}.get(session, "📌")
    await update.message.reply_text(
        f"{icon} *Logged!* ✅\n\n"
        f"_{text}_\n\n"
        f"Keep it up, Bhavya! 💪",
        parse_mode="Markdown",
    )
    logger.info(f"Logged [{session}] update from {chat_id}: {text[:60]}")


# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Register handlers
    app.add_handler(CommandHandler("start",  start))
    app.add_handler(CommandHandler("update", manual_update))
    app.add_handler(CommandHandler("log",    view_log))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Scheduler — using PTB's built-in job_queue (runs in same event loop as bot)
    tz = pytz.timezone(TIMEZONE)
    jq = app.job_queue
    jq.run_daily(morning_job, time=datetime.now(tz).replace(hour=10, minute=0, second=0, microsecond=0).timetz())
    jq.run_daily(midday_job,  time=datetime.now(tz).replace(hour=12, minute=0, second=0, microsecond=0).timetz())
    jq.run_daily(evening_job, time=datetime.now(tz).replace(hour=20, minute=0, second=0, microsecond=0).timetz())

    logger.info(f"Bot started. Scheduled at 10 AM / 12 PM / 8 PM {TIMEZONE}")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
