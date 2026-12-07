import os
import threading
from flask import Flask
from google import genai
from google.genai import types
from rubpy.bot import BotClient, filters

RUBIKA_TOKEN = os.environ.get("RUBIKA_TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_KEY")

ai_client = genai.Client(api_key=GEMINI_KEY)
bot = BotClient(RUBIKA_TOKEN)

SYSTEM_PROMPT = (
    "تو یک دستیار هوش مصنوعی فارسی‌زبان، باهوش، صمیمی، شوخ‌طبع و بسیار دقیق هستی. "
    "به تمام سوالات کاربر در هر زمینه‌ای (عمومی، درسی، شخصی، نوشتن متن و گپ آزاد) با لحنی دوستانه و طبیعی پاسخ بده. "
    "هیچ‌وقت نگو به همکارم یا پشتیبانی می‌گم؛ خودت مستقیم و کامل جواب بده."
)

@bot.on_update(filters.private)
async def handle_message(client, message):
    text = getattr(message, "text", None)
    if not text:
        return
    if text.strip() == "/start":
        await message.reply("سلام! 👋 من دستیار هوش مصنوعی هستم. هر سوالی داری بپرس تا کمکت کنم!")
        return
    try:
        response = ai_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=text,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            )
        )
        reply_text = response.text or "الان نتونستم جواب رو بسازم، دوباره بفرست."
        await message.reply(reply_text)
    except Exception:
        await message.reply("یه لحظه ارتباطم با سرور قطع شد، دوباره پیامت رو بفرست!")

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()
    bot.run()
  
