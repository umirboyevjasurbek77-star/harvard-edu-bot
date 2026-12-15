import os
import logging
from supabase import create_client
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.environ["BOT_TOKEN"]
BASE_URL = os.environ["RENDER_EXTERNAL_URL"]
PORT = int(os.environ.get("PORT", "10000"))

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]
db = create_client(SUPABASE_URL, SUPABASE_KEY)
ADMIN_IDS = [
    int(x.strip())
    for x in os.environ.get("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
]

def is_admin(user_id):
    return user_id in ADMIN_IDS

FULL_NAME, PHONE, PARENT_PHONE = range(3)
GROUP_NAME, GROUP_SUBJECT, GROUP_FEE = range(3, 6)
async def add_student_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Ruxsat yo‘q.")
        return ConversationHandler.END

    await update.message.reply_text("O‘quvchining ism-familiyasini kiriting:")
    return FULL_NAME
async def add_student_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["full_name"] = update.message.text
    await update.message.reply_text("O‘quvchining telefon raqamini kiriting:")
    return PHONE
async def add_student_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["phone"] = update.message.text
    await update.message.reply_text("O‘quvchining ota-onasi telefon raqamini kiriting:")
    return PARENT_PHONE
async def add_student_parent_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    parent_phone = update.message.text

    try:
        db.table("students").insert({
            "full_name": context.user_data["full_name"],
            "phone": context.user_data["phone"],
            "parent_phone": parent_phone
        }).execute()

        await update.message.reply_text("✅ O‘quvchi muvaffaqiyatli bazaga qo‘shildi!")

    except Exception:
        logger.exception("O‘quvchini saqlashda xatolik")
        await update.message.reply_text("❌ O‘quvchini saqlashda xatolik yuz berdi.")

    context.user_data.clear()
    return ConversationHandler.END
async def add_group_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Ruxsat yo‘q.")
        return ConversationHandler.END

    await update.message.reply_text("Guruh nomini kiriting (masalan, BIO-01):")
    return GROUP_NAME
async def add_group_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["group_name"] = update.message.text.strip()
    await update.message.reply_text(
        "Guruh fanini kiriting (Biologiya yoki Kimyo):"
    )
    return GROUP_SUBJECT
async def add_group_subject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    subject = update.message.text.strip().capitalize()

    if subject not in ["Biologiya", "Kimyo"]:
        await update.message.reply_text(
            "❌ Faqat Biologiya yoki Kimyo deb kiriting."
        )
        return GROUP_SUBJECT

    context.user_data["group_subject"] = subject
    await update.message.reply_text("Guruhning oylik to‘lovini so‘mda kiriting:")
    return GROUP_FEE
async def add_group_fee(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        fee = float(update.message.text.replace(" ", "").replace(",", ""))

        if fee <= 0:
            raise ValueError

    except ValueError:
        await update.message.reply_text(
            "❌ To‘lov summasini to‘g‘ri kiriting. Masalan: 500000"
        )
        return GROUP_FEE

    try:
        db.table("groups").insert({
            "name": context.user_data["group_name"],
            "subject": context.user_data["group_subject"],
            "monthly_fee": fee
        }).execute()

        await update.message.reply_text(
            "✅ Guruh muvaffaqiyatli yaratildi!"
        )

    except Exception:
        logger.exception("Guruhni saqlashda xatolik")
        await update.message.reply_text(
            "❌ Guruhni yaratishda xatolik yuz berdi."
        )

    context.user_data.clear()
    return ConversationHandler.END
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
async def admin_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if is_admin(user_id):
        await update.message.reply_text(
            "✅ Siz HARVARD EDU administratorisiz!"
        )
    else:
        await update.message.reply_text(
            "⛔ Sizda administrator huquqi mavjud emas."
        )
async def students_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Ruxsat yo‘q.")
        return

    try:
        result = (
            db.table("students")
            .select("id, full_name, phone, parent_phone")
            .order("id")
            .execute()
        )

        students = result.data

        if not students:
            await update.message.reply_text("Hozircha o‘quvchilar mavjud emas.")
            return

        message = "🎓 O‘QUVCHILAR RO‘YXATI:\n\n"

        for student in students[:30]:
            message += (
                f"🆔 {student['id']}\n"
                f"👤 {student['full_name']}\n"
                f"📱 {student.get('phone') or 'Kiritilmagan'}\n"
                f"👨‍👩‍👦 Ota-ona: {student.get('parent_phone') or 'Kiritilmagan'}\n\n"
            )

        await update.message.reply_text(message)

    except Exception:
        logger.exception("O‘quvchilar ro‘yxatida xatolik")
        await update.message.reply_text("❌ Ma’lumotlarni olishda xatolik.")


async def dbtest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        db.table("students").select("id").limit(1).execute()
        await update.message.reply_text(
            "✅ Supabase bazasiga ulanish muvaffaqiyatli!"
        )
    except Exception:
        logger.exception("Supabase ulanish xatosi")
        await update.message.reply_text(
            "❌ Baza bilan ulanishda xatolik. Administrator tekshirishi kerak."
        )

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
    application.add_handler(CommandHandler("admin", admin_check))
    application.add_handler(CommandHandler("students", students_list))
        application.add_handler(
        ConversationHandler(
            entry_points=[CommandHandler("addstudent", add_student_start)],
            states={
                FULL_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_student_name)],
                PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_student_phone)],
                PARENT_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_student_parent_phone)],
            },
            fallbacks=[],
        )
    )

    application.add_handler(
        ConversationHandler(
            entry_points=[CommandHandler("addgroup", add_group_start)],
            states={
                GROUP_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_group_name)],
                GROUP_SUBJECT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_group_subject)],
                GROUP_FEE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_group_fee)],
            },
            fallbacks=[],
        )
)
    application.add_handler(
    ConversationHandler(
        entry_points=[CommandHandler("addstudent", add_student_start)],
        states={
            FULL_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_student_name)
            ],
            PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_student_phone)
            ],
            PARENT_PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, add_student_parent_phone)
            ],
        },
        fallbacks=[],
    )
    )
    application.add_handler(
        ConversationHandler(
            entry_points=[CommandHandler("addgroup", add_group_start)],
            states={
                GROUP_NAME: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, add_group_name)
                ],
                GROUP_SUBJECT: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, add_group_subject)
                ],
                GROUP_FEE: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, add_group_fee)
                ],
            },
            fallbacks=[],
        )
        )
    application.add_handler(CommandHandler("dbtest", dbtest))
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
