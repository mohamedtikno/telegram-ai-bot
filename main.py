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
                results.append({"title": r.get("title",""), "url": r.get("href",""), "body": r.get("body","")})
    except Exception as e:
        print(e)
    return results

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلا بيك 👋 اسألني أي حاجة، هدور وأرد عليك بالمصدر")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = update.message.text
    msg = await update.message.reply_text("بدور وبفكر... ⏳")
    sources = search_web(question)
    sources_text = "".join(f"[{i}] {s['title']}\n{s['body']}\n{s['url']}\n\n" for i,s in enumerate(sources,1))
    prompt = f"""انت مساعد ذكي بترد بالعربي المصري البسيط زي شات جي بي تي.
جاوب اعتمادا على المصادر لو مفيدة، وحط رقم المصدر جنب المعلومة [1] [2].
متخترعش مصادر.

المصادر:
{sources_text}

سؤال المستخدم: {question}"""
    try:
        response = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
        answer = response.text
    except Exception
