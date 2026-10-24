import os
import logging
import requests
import asyncio

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

CITIES = {
    "kyiv": {"name": "Київ", "lat": 50.4501, "lon": 30.5234},
    "kharkiv": {"name": "Харків", "lat": 49.9935, "lon": 36.2304},
    "lviv": {"name": "Львів", "lat": 49.8397, "lon": 24.0297}
}


def get_weather(latitude, longitude, day):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
        "daily": "temperature_2m_max,temperature_2m_min,wind_speed_10m_max,precipitation_sum",
        "timezone": "auto",
        "forecast_days": 2
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()

    if day == "today":
        current = data["current"]

        return (
            f"☀️ Погода зараз:\n\n"
            f"🌡️ Температура: {current['temperature_2m']} °C\n"
            f"💧 Вологість: {current['relative_humidity_2m']} %\n"
            f"💨 Вітер: {current['wind_speed_10m']} км/год\n"
            f"🌧️ Поточні опади: {current['precipitation']} мм"
        )

    elif day == "tomorrow":
        daily = data["daily"]

        return (
            f"🌦️ Прогноз на завтра:\n\n"
            f"🌡️ Максимальна температура: {daily['temperature_2m_max'][1]} °C\n"
            f"❄️ Мінімальна температура: {daily['temperature_2m_min'][1]} °C\n"
            f"💨 Максимальний вітер: {daily['wind_speed_10m_max'][1]} км/год\n"
            f"🌧️ Опади за добу: {daily['precipitation_sum'][1]} мм"
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    keyboard = [
        [InlineKeyboardButton("☀️ Погода сьогодні", callback_data="today")],
        [InlineKeyboardButton("🌦️ Прогноз на завтра", callback_data="tomorrow")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🌤️ Weather Assistant - помічник для отримання актуальної інформації про погоду.\n\n"
        "Будь ласка, оберіть необхідну опцію:",
        reply_markup=reply_markup
    )


async def location_menu(query):
    keyboard = [
        [InlineKeyboardButton("📍 Моє місцезнаходження", callback_data="location")],
        [InlineKeyboardButton("🏙️ Київ", callback_data="kyiv")],
        [InlineKeyboardButton("🏙️ Харків", callback_data="kharkiv")],
        [InlineKeyboardButton("🏙️ Львів", callback_data="lviv")],
        [InlineKeyboardButton("↩️ Назад", callback_data="back")]
    ]

    await query.edit_message_text(
        "📍 Де ви хочете перевірити погоду?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


def main_menu_button():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏠 Головне меню", callback_data="home")]
    ])


async def button_tap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "today":
        context.user_data["day"] = "today"
        await location_menu(query)

    elif query.data == "tomorrow":
        context.user_data["day"] = "tomorrow"
        await location_menu(query)

    elif query.data in CITIES:
        city = CITIES[query.data]
        day = context.user_data.get("day")

        if day not in ("today", "tomorrow"):
            await query.edit_message_text(
                "Спочатку оберіть день через /start."
            )
            return

        try:
            weather = await asyncio.to_thread(
                get_weather, city["lat"], city["lon"], day
            )

            await query.edit_message_text(
                f"🏙️ {city['name']}\n\n{weather}",
                reply_markup=main_menu_button()
            )

        except (requests.RequestException, ValueError, KeyError, IndexError):
            await query.edit_message_text(
                "❌ Не вдалося отримати погоду.",
                reply_markup=main_menu_button()
            )

    elif query.data == "location":
        context.user_data["search"] = "location"

        keyboard = [
            [KeyboardButton("📍 Надіслати геолокацію", request_location=True)],
            [KeyboardButton("↩️ Назад")]
        ]

        await query.message.reply_text(
            "📍 Надішліть своє місцезнаходження:",
            reply_markup=ReplyKeyboardMarkup(
                keyboard,
                resize_keyboard=True
            )
        )

    elif query.data in ("back", "home"):

        context.user_data.clear()

        keyboard = [
            [InlineKeyboardButton("☀️ Погода сьогодні", callback_data="today")],
            [InlineKeyboardButton("🌦️ Прогноз на завтра", callback_data="tomorrow")]
        ]

        await query.edit_message_text(
            "🌤️ Weather Assistant - помічник для отримання актуальної інформації про погоду.\n\n"
            "Будь ласка, оберіть необхідну опцію:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


async def get_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("search") != "location":
        await update.message.reply_text(
            "Спочатку оберіть опцію через /start."
        )
        return

    latitude = update.message.location.latitude
    longitude = update.message.location.longitude
    day = context.user_data.get("day")

    try:
        weather = await asyncio.to_thread(
            get_weather, latitude, longitude, day
        )

        await update.message.reply_text(
            "📍 Геолокацію отримано.",
            reply_markup=ReplyKeyboardRemove()
        )

        await update.message.reply_text(
            f"📍 Погода за вашим місцезнаходженням\n\n{weather}",
            reply_markup=main_menu_button()
        )

        context.user_data.pop("search", None)

    except (requests.RequestException, ValueError, KeyError, IndexError):
        await update.message.reply_text(
            "❌ Не вдалося отримати погоду. Спробуйте пізніше.",
            reply_markup=ReplyKeyboardRemove()
        )


async def text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "↩️ Назад":
        context.user_data.pop("search", None)

        await update.message.reply_text(
            "Повернення до вибору місця.",
            reply_markup=ReplyKeyboardRemove()
        )

        keyboard = [
            [InlineKeyboardButton("📍 Моє місцезнаходження", callback_data="location")],
            [InlineKeyboardButton("🏙️ Київ", callback_data="kyiv")],
            [InlineKeyboardButton("🏙️ Харків", callback_data="kharkiv")],
            [InlineKeyboardButton("🏙️ Львів", callback_data="lviv")],
            [InlineKeyboardButton("↩️ Назад", callback_data="back")]
        ]

        await update.message.reply_text(
            "📍 Де ви хочете перевірити погоду?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не знайдено у файлі .env")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_tap))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_message))
    app.add_handler(MessageHandler(filters.LOCATION, get_location))

    print("Бот запущений!")
    app.run_polling()

if __name__ == "__main__":
    main()
