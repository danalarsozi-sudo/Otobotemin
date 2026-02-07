import logging
import random
from flask import Flask
from threading import Thread
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# --- WEB SUNUCUSU (7/24 Aktif Tutma) ---
app = Flask('')

@app.route('/')
def home():
    return "Video Havuzu Botu Aktif!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- BOT AYARLARI ---
TOKEN = "8307279219:AAGd8nIY9jmttygRobKimbP0r7QwUdMScDo"

# Buraya videoların File ID'lerini kaydedeceğiz. 
# Not: Bot yeniden başlarsa bu liste sıfırlanır. 
# Kalıcı olması için ileride veritabanı ekleyebiliriz.
video_havuzu = []

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ Bot Hazır!\n\n"
        "1. Beğendiğin videolara sahip kanallardan bana video YÖNLENDİR (Forward).\n"
        "2. Ben o videoları hafızama kaydedeceğim.\n"
        "3. Sonra 'gonder' yazınca o videolardan rastgele birini atacağım!"
    )

async def video_kaydet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Yönlendirilen veya gönderilen videoları havuzuna ekler."""
    if update.message.video:
        file_id = update.message.video.file_id
        if file_id not in video_havuzu:
            video_havuzu.append(file_id)
            await update.message.reply_text(f"📥 Video havuzuna eklendi! Toplam video sayısı: {len(video_havuzu)}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """'gonder' yazınca havuzdan video atar."""
    text = update.message.text.lower().strip()
    
    if text == "gonder":
        if not video_havuzu:
            await update.message.reply_text("❌ Havuzda henüz video yok! Lütfen önce bana birkaç video yönlendir.")
            return

        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="upload_video")
        
        # Havuzdan rastgele bir video seç
        rastgele_video = random.choice(video_havuzu)
        
        try:
            await update.message.reply_video(
                video=rastgele_video,
                caption="🎬 İşte havuzdan senin için seçilen video!",
                supports_streaming=True
            )
        except Exception as e:
            logging.error(f"Gönderim hatası: {e}")
            await update.message.reply_text("Videoyu gönderirken bir sorun oluştu.")

if __name__ == '__main__':
    keep_alive()
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Video geldiğinde kaydet
    application.add_handler(MessageHandler(filters.VIDEO, video_kaydet))
    
    # Komut ve mesajları yönet
    application.add_handler(CommandHandler('start', start))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    
    print("Video Havuzu Botu Başlatıldı...")
    application.run_polling()
