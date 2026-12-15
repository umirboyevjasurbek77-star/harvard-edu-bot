import os
import logging
from flask import Flask, request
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
WEBHOOK_URL = os.environ["WEBHOOK_URL"]

MENU = [
    ["📅 Dars jadvali", "📋 Davomat"],
    ["📝 Test natijalari", "💳 To‘lovlar"],
    ["⚠️ Qarzdorlik", "📞 Administrator"],
]

app_web = Flask(__name__)
bot_app = Application.builder().token(TOKEN).build()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = ReplyKeyboardMarkup(MENU, resize_keyboard=True)
    await update.message.reply_text(
        "🎓 HARVARD EDU BOT ga xush kelibsiz!\n\n"
        "Kerakli bo‘limni tanlang:",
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

bot_app.add_handler(CommandHandler("start", start))
bot_app.add_handler(CommandHandler("help", help_command))
bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))

@app_web.get("/")
def home():
    return "HARVARD EDU BOT ishlayapti!"

@app_web.post("/webhook")
async def webhook():
    data = request.get_json(force=True)
    update = Update.de_json(data, bot_app.bot)
    await bot_app.process_update(update)
    return "OK"

@app_web.post("/set-webhook")
async def set_webhook():
    await bot_app.bot.set_webhook(f"{WEBHOOK_URL}/webhook")
    return "Webhook sozlandi!"

async def initialize():
    await bot_app.initialize()
    await bot_app.start()

@app_web.before_request
def ensure_started():
    import asyncio
    if not getattr(bot_app, "_started_once", False):
        pass

import asyncio

@app_web.before_request
async def start_bot():
    if not getattr(app_web, "_bot_initialized", False):
        await initialize()
        app_web._bot_initialized = True
    
