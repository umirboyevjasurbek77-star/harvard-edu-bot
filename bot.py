
import os
import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["BOT_TOKEN"]
BASE_URL = os.environ["RENDER_EXTERNAL_URL"]
PORT = int(os.environ.get("PORT", "10000"))

MENU = [
    ["📅 Dars jadvali", "📋 Davomat"],
    ["📝 Test natijalari", "💳 To‘lovlar"],
    ["⚠️ Qarzdorlik", "📞 Administrator"],
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = ReplyKeyboardMarkup(MENU, resize_keyboard=True)
    await update.message.reply_text(
        "🎓 HARVARD EDU BOT ga xush kelibsiz!",
        reply_markup=keyboard,
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Yordam uchun menyudan bo‘limni tanlang.")

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    messages = {
        "📅 Dars jadvali": "Dars jadvali hozircha tizimga kiritilmagan.",
        "📋 Davomat": "Davomat ma’lumotlari hozircha mavjud emas.",
        "📝 Test natijalari": "Test natijalari hozircha mavjud emas.",
        "💳 To‘lovlar": "To‘lov ma’lumotlari uchun administratorga murojaat qiling.",
        "⚠️ Qarzdorlik": "Qarzdorlik ma’lumotlari hozircha mavjud emas.",
        "📞 Administrator": "Administrator bilan bog‘lanish uchun markazga murojaat qiling.",
    }
    await update.message.reply_text(
        messages.get(update.message.text, "Menyudan bo‘limni tanlang.")
    )

def main():
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, reply)
    )

    application.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path="telegram",
        webhook_url=f"{BASE_URL}/telegram",
    )

if __name__ == "__main__":
    main()
    
