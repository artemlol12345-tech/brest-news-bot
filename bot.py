import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import asyncio
import nest_asyncio

nest_asyncio.apply()

TOKEN = "8286085194:AAGfE7K1JWT-2qzVVr8MnTM2GTWH5YM8EfU"

URL = "https://city-brest.gov.by/ru/svedenia-ob-ob-str-ru/"


CHAT_ID = 729422699

last_news_link = ""

def get_latest_news():

    response = requests.get(URL)
    soup = BeautifulSoup(response.text, "html.parser")

    import re

    content = soup.find("main")

    if not content:
        content = soup

    links = content.find_all("a")

    full_text = soup.get_text(" ", strip=True)

    dates = re.findall(
        r"\d{2}\.\d{2}\.\d{4}",
        full_text
    )

    date = dates[0] if dates else "Дата не найдена"

    for link in links:

        title = link.get_text(" ", strip=True)
        href = link.get("href")

        if not title or not href:
            continue

        if (
            len(title) > 80
            and "ИЗМЕНЕНИЯ" in title.upper()
        ):

            if not href.startswith("http"):
                href = "https://city-brest.gov.by" + href

            return {
                "title": title,
                "date": date,
                "link": href
            }

    return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "✅ Бот мониторинга работает\n\n"
        "Команды:\n"
        "/last — последняя новость"
    )

async def last(update: Update, context: ContextTypes.DEFAULT_TYPE):

    news = get_latest_news()

    if news:

        await update.message.reply_text(
            f"📰 Последняя новость:\n\n"
            f"📰 Название:\n{news['title']}\n\n"
f"📅 Дата:\n{news['date']}\n\n"
f"🔗 Ссылка:\n{news['link']}"
        )

    else:

        await update.message.reply_text(
            "Не удалось получить новость"
        )

async def monitor_news(app):

    global last_news_link

    while True:

        try:

            news = get_latest_news()

            if news:

                if last_news_link == "":
                    last_news_link = news["link"]

                elif news["link"] != last_news_link:

                    await app.bot.send_message(
                        chat_id=CHAT_ID,
                        text=(
                            f"🔔 Новая новость:\n\n"
                            f"📰 Название:\n{news['title']}\n\n"
f"📅 Дата:\n{news['date']}\n\n"
f"🔗 Ссылка:\n{news['link']}"
                        )
                    )

                    print("Новая новость:", news["title"])

                    last_news_link = news["link"]

        except Exception as e:

            print("Ошибка:", e)

        await asyncio.sleep(300)

async def main():

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("last", last))

    asyncio.create_task(monitor_news(app))

    print("Бот запущен ✅")

    await app.run_polling()

loop = asyncio.get_event_loop()
loop.run_until_complete(main())