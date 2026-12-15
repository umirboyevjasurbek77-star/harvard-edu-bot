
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

MENU = [
    ["📅 Dars jadvali", "📋 Davomat"],
    ["📝 Test natijalari", "💳 To‘lovlar"],
    ["⚠️ Qarzdorlik", "📞 Administrator"],
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = ReplyKeyboardMarkup(
        MENU, resize_keyboard=True
    )
    await update.message.reply_text(
        "Assalomu alaykum!\n\n"
        "🎓 HARVARD EDU BOT ga xush kelibsiz!\n\n"
        "Kerakli bo‘limni tanlang:",
        reply_markup=keyboard,
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Yordam uchun menyudan kerakli bo‘limni tanlang."
    )

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    messages = {
        "📅 Dars jadvali": "📅 Dars jadvali hozircha tizimga kiritilmagan.",
        "📋 Davomat": "📋 Davomat ma’lumotlari hozircha mavjud emas.",
        "📝 Test natijalari": "📝 Test natijalari hozircha mavjud emas.",
        "💳 To‘lovlar": "💳 To‘lov ma’lumotlarini ko‘rish uchun administratorga murojaat qiling.",
        "⚠️ Qarzdorlik": "⚠️ Qarzdorlik ma’lumotlari hozircha mavjud emas.",
        "📞 Administrator": "📞 Administrator bilan bog‘lanish uchun markaz ma’muriyatiga murojaat qiling.",
    }

    await update.message.reply_text(
        messages.get(text, "Menyudan kerakli bo‘limni tanlang.")
    )

def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN sozlanmagan!")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))

    app.run_polling()

if __name__ == "__main__":
    main()
  
