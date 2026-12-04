
import os
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from google import genai
from ddgs import DDGS

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["BOT_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]

ai = genai.Client(api_key=GEMINI_KEY)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Привет! Я KYOS BOT!\n\n"
        "Задавай мне вопросы. Я помогу тебе!"
    )

async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = update.message.text

    try:
        results = list(DDGS().text(question, max_results=3))
        search = "\n".join(
            item["title"] + ": " + item["body"]
            for item in results
        )

        response = ai.models.generate_content(
            model="gemini-2.5-flash",
            contents=(
                "Ответь на вопрос пользователя. "
                "Учитывай результаты поиска, если они есть.\n\n"
                f"Поиск:\n{search}\n\n"
                f"Вопрос: {question}"
            )
        )

        text = response.text or "Не удалось получить ответ."
        await update.message.reply_text(text[:4000])

    except Exception:
        logging.exception("Ошибка")
        await update.message.reply_text(
            "Произошла ошибка. Попробуй ещё раз."
        )

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, answer)
)

app.run_polling()
