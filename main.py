from pyrogram import Client, filters, enums
from threading import Thread
from flask import Flask
import os

# ENV variables
API_ID = int(os.environ.get("API_ID"))
API_HASH = os.environ.get("API_HASH")
SESSION_STRING = os.getenv("SESSION_STRING")
SOURCE_CHANNELS = list(map(int, os.getenv("SOURCE_CHANNELS").split(",")))
TARGET_CHANNEL = int(os.getenv("TARGET_CHANNEL"))


# Initialize Pyrogram
app = Client(
    name="user-forwarder",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=SESSION_STRING
)

# Respond to all messages (except the bot's own)
@app.on_message(filters.chat(SOURCE_CHANNELS))
async def copy_media(client, message):

    try:
        # VIDEO
        if message.video:
            await client.send_video(
                chat_id=TARGET_CHANNEL,
                video=message.video.file_id,
                caption=message.caption
            )

        # DOCUMENT (FILES)
        elif message.document:
            await client.send_document(
                chat_id=TARGET_CHANNEL,
                document=message.document.file_id,
                caption=message.caption
            )

    except Exception as e:
        print(f"Failed for message {message.id}: {e}")

# Flask dummy server to keep Koyeb service alive
web = Flask(__name__)

@web.route('/')
def home():
    return "✅ Bot is running!", 200

def run_web():
    web.run(host="0.0.0.0", port=8080)

def run_bot():
    app.run()

# Start both bot and Flask in parallel threads
if __name__ == "__main__":
    Thread(target=run_web).start()
    run_bot()
