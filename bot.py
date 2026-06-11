import os
import json
import logging
import asyncio
import threading
from flask import Flask, request
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Bot
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, CallbackQueryHandler, filters

BOT_TOKEN = "8983707516:AAFKyeq4KLUikh2wI_J2H_yDWQvJqUoKLBY"
CHAT_ID = "1153872007"

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot_client = Bot(token=BOT_TOKEN)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_message = "📊 *مرحباً بك في بوت SPX500 Alerts!*\n\n✅ البوت يتابع استراتيجيتك على الدعم والمقاومة + 100 EMA.\n\nللتحقق من حالة البوت اكتب /status"
    await update.message.reply_text(welcome_message, parse_mode='Markdown')

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status_message = "✅ *حالة البوت: يعمل بنجاح ومستعد لاستقبال التنبيهات*"
    await update.message.reply_text(status_message, parse_mode='Markdown')

def format_alert_message(signal_type, price, level, level_type, ema_distance, strength, timestamp):
    emoji = "🟢" if "BULLISH" in signal_type or "SUPPORT" in level_type else "🔴"
    return f"{emoji} *تنبيه جديد من TradingView*\n\n💰 السعر: `{price}`\n📊 المستوى: {level} ({level_type})\n📏 البعد عن EMA: {ema_distance}"

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.get_json()
        if data:
            message = format_alert_message(
                signal_type=data.get('signal_type', 'UNKNOWN'),
                price=data.get('price', 0),
                level=data.get('level', 0),
                level_type=data.get('level_type', 'UNKNOWN'),
                ema_distance=data.get('ema_distance', 0),
                strength=data.get('strength', 'MEDIUM'),
                timestamp=data.get('time', 'Unknown')
            )
            asyncio.run(bot_client.send_message(chat_id=CHAT_ID, text=message, parse_mode='Markdown'))
            return {'status': 'success'}, 200
    except Exception as e:
        logger.error(f"Error: {e}")
        return {'status': 'error'}, 500
    return {'status': 'no_data'}, 400

@app.route('/')
def index():
    return {'status': 'Bot is running'}

def run_telegram_polling():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("status", status_command))
    application.run_polling(close_loop=False)

threading.Thread(target=run_telegram_polling, daemon=True).start()

if name == '__main__':
    app.run(host="0.0.0.0", port=int(os.environ.get('PORT', 5000)))
