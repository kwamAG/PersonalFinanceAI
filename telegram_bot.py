"""Minimal Telegram personal finance chat agent."""

import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

from app_config import ask_financial_ai
from data_bridge import get_financial_snapshot

load_dotenv()

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("telegram_bot")

WELCOME_TEXT = (
    "PersonalFinanceAI is online.\n"
    "Send any money question and I will answer with your current snapshot context."
)


def _authorized(user_id: str) -> bool:
    raw = os.getenv("AUTHORIZED_USER_IDS", "").strip()
    if not raw:
        return True
    allowed = {item.strip() for item in raw.split(",") if item.strip()}
    return user_id in allowed


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(WELCOME_TEXT)


async def cmd_whoami(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None or update.effective_user is None:
        return
    user = update.effective_user
    await update.message.reply_text(f"Your Telegram user ID is: {user.id}")


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None or update.message.text is None or update.effective_user is None:
        logger.warning("Skipping update with missing message/user context")
        return

    user = update.effective_user
    user_id = str(user.id)
    username = user.username or "(no_username)"
    text = update.message.text.strip()

    logger.info("Incoming message user_id=%s username=%s text=%r", user_id, username, text[:200])

    if not _authorized(user_id):
        logger.warning("Unauthorized message user_id=%s username=%s", user_id, username)
        await update.message.reply_text("Access denied.")
        return

    if not text:
        logger.info("Ignoring empty message user_id=%s", user_id)
        return

    await update.message.reply_chat_action(action="typing")

    try:
        financial_data = get_financial_snapshot()
        logger.info(
            "Loaded snapshot user_id=%s cash=%.2f investments=%.2f debt=%.2f",
            user_id,
            float(financial_data.get("cash", 0) or 0),
            float(financial_data.get("investments", 0) or 0),
            float(financial_data.get("debt", 0) or 0),
        )

        reply = ask_financial_ai(text, financial_data)
        logger.info("Sending reply user_id=%s chars=%d", user_id, len(reply))
        await update.message.reply_text(reply)
    except Exception:
        logger.exception("Failed to process message user_id=%s", user_id)
        await update.message.reply_text(
            "I hit an internal error. Check the bot terminal logs for details."
        )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN in .env")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("whoami", cmd_whoami))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("Telegram agent running. LOG_LEVEL=%s", LOG_LEVEL)
    app.run_polling()


if __name__ == "__main__":
    main()
