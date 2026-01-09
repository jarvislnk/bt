import os
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

TOKEN = "8558955938:AAHllLZTEP8xQ-8tI_ME5NDwlx7Dvk0Q20Y"
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📥 Envoie un lien TikTok / Instagram / YouTube\n"
        "Je supprime le watermark et te laisse choisir la qualité."
    )

# ---------------- LINK HANDLER ----------------
async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    context.user_data["url"] = url

    keyboard = [
        [
            InlineKeyboardButton("🎥 HD", callback_data="video_hd"),
            InlineKeyboardButton("🎥 SD", callback_data="video_sd")
        ],
        [
            InlineKeyboardButton("🎧 Audio MP3", callback_data="audio")
        ]
    ]

    await update.message.reply_text(
        "Choisis la qualité 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ---------------- DOWNLOAD ----------------
async def download_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    choice = query.data
    url = context.user_data.get("url")

    await query.edit_message_text("⏳ Téléchargement en cours...")

    if choice == "audio":
        ydl_opts = {
            "format": "bestaudio",
            "outtmpl": f"{DOWNLOAD_DIR}/%(id)s.%(ext)s",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3"
            }],
            "quiet": True
        }

    elif choice == "video_hd":
        ydl_opts = {
            "format": "bestvideo+bestaudio/best",
            "merge_output_format": "mp4",
            "outtmpl": f"{DOWNLOAD_DIR}/%(id)s.%(ext)s",
            "quiet": True
        }

    else:  # SD
        ydl_opts = {
            "format": "mp4",
            "outtmpl": f"{DOWNLOAD_DIR}/%(id)s.%(ext)s",
            "quiet": True
        }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        if choice == "audio":
            filename = filename.replace(".webm", ".mp3").replace(".m4a", ".mp3")
            await query.message.reply_audio(audio=open(filename, "rb"))
        else:
            await query.message.reply_video(video=open(filename, "rb"))

        os.remove(filename)

    except Exception as e:
        await query.message.reply_text("❌ Erreur lors du téléchargement")

# ---------------- MAIN ----------------
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(download_media))

    print("Bot en ligne...")
    app.run_polling()

if __name__ == "__main__":
    main()