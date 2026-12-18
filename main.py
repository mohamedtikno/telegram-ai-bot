import os
from threading import Thread
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
from google import genai
from ddgs import DDGS

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_KEY"]
client = genai.Client(api_key=GEMINI_KEY)

def search_web(query):
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=5):
                results.append(r)
    except Exception as e:
        print(e)
    return results

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلا بيك، اسألني أي حاجة وهدور وأرد عليك بالمصدر")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = update.message.text
    msg = await update.message.reply_text("بدور وبفكر...")
    sources = search_web(question)
    sources_text = ""
    for i, s in enumerate(sources, 1):
        sources_text += "[" + str(i) + "] " + s.get("title", "") + "\n"
        sources_text += s.get("body", "") + "\n"
        sources_text += s.get("href", "") + "\n\n"
    prompt = "انت مساعد ذكي بترد بالعربي المصري البسيط. جاوب اعتمادا على المصادر لو مفيدة وحط رقم المصدر جنب المعلومة. متخترعش مصادر.\n\nالمصادر:\n" + sources_text + "\nسؤال المستخدم: " + question
    try:
        response = client.models.generate_content(model="gemini-3.8-flash"", contents=prompt)
        answer = response.text
    except Exception as e:
        answer = "حصلت مشكلة: " + str(e)
    if sources:
        answer += "\n\nالمصادر:\n"
        for i, s in enumerate(sources, 1):
            answer += str(i) + ". " + s.get("title", "") + "\n" + s.get("href", "") + "\n"
    await msg.edit_text(answer[:4000], disable_web_page_preview=True)

web = Flask(__name__)

@web.route('/')
def home():
    return "Bot is alive!"

def run_web():
    web.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))

Thread(target=run_web, daemon=True).start()

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
print("Bot running...")
app.run_polling()
