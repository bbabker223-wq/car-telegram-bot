from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, ConversationHandler
from telegram import ReplyKeyboardRemove
import sqlite3

TOKEN = "8328705400:AAHvExlsI-fUTD4sL6NS2gp1yr38TGaoL2w"
ADMIN_ID = 7942621245  # ضع رقمك هنا

PHOTO, PLATE, LOCATION = range(3)

def start(update, context):
    update.message.reply_text(
        "👋 مرحبًا بك!\n"
        "🔍 للبحث عن سيارة أرسل نمرة العربية فقط.\n"
        "💾 لإضافة سيارة (للمشرف فقط) استخدم /add"
    )

def add_start(update, context):
    if update.message.from_user.id != ADMIN_ID:
        update.message.reply_text("❌ هذا الأمر محصور بالمشرف فقط.")
        return ConversationHandler.END
    update.message.reply_text("📸 أرسل صورة السيارة:")
    return PHOTO

def add_photo(update, context):
    context.user_data['photo_id'] = update.message.photo[-1].file_id
    update.message.reply_text("✏️ الآن أرسل نمرة السيارة:")
    return PLATE

def add_plate(update, context):
    context.user_data['plate'] = update.message.text.strip()
    update.message.reply_text("📍 وأخيرًا، أرسل مكان السيارة:")
    return LOCATION

def add_location(update, context):
    plate = context.user_data['plate']
    photo_id = context.user_data['photo_id']
    location = update.message.text.strip()

    conn = sqlite3.connect("cars.db")
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO cars (plate, location, photo_id) VALUES (?, ?, ?)",
              (plate, location, photo_id))
    conn.commit()
    conn.close()

    update.message.reply_text(f"✅ تم إضافة السيارة: {plate}\nالمكان: {location}", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def cancel(update, context):
    update.message.reply_text("❌ تم إلغاء العملية.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def search_car(update, context):
    plate = update.message.text.strip()

    conn = sqlite3.connect("cars.db")
    c = conn.cursor()
    c.execute("SELECT location, photo_id FROM cars WHERE plate = ?", (plate,))
    result = c.fetchone()
    conn.close()

    if result:
        location, photo_id = result
        update.message.reply_photo(
            photo=photo_id,
            caption=f"🚗 تم العثور على السيارة\n📍 المكان: {location}"
        )
    else:
        update.message.reply_text("❌ لم يتم العثور على هذه النمرة")

updater = Updater(TOKEN, use_context=True)
dp = updater.dispatcher

dp.add_handler(CommandHandler("start", start))

# إضافة السيارات
conv_handler = ConversationHandler(
    entry_points=[CommandHandler('add', add_start)],
    states={
        PHOTO: [MessageHandler(Filters.photo, add_photo)],
        PLATE: [MessageHandler(Filters.text & ~Filters.command, add_plate)],
        LOCATION: [MessageHandler(Filters.text & ~Filters.command, add_location)],
    },
    fallbacks=[CommandHandler('cancel', cancel)],
)

dp.add_handler(conv_handler)

# البحث عن السيارات
dp.add_handler(MessageHandler(Filters.text & ~Filters.command, search_car))

updater.start_polling()
updater.idle()