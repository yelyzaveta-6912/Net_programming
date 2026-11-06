from datetime import date, timedelta

import requests
from flask import Flask, request

app = Flask(__name__)


def get_currency(day):
    url = "https://bank.gov.ua/NBU_Exchange/exchange_site"

    if day == "today":
        selected_date = date.today()
    elif day == "yesterday":
        selected_date = date.today() - timedelta(days=1)

    formatted_date = selected_date.strftime("%Y%m%d")

    params = {
        "start": formatted_date,
        "end": formatted_date,
        "valcode": "usd",
        "json": ""
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()

    if not data:
        raise ValueError("Курс за вказану дату не знайдено")

    rate = data[0]["rate"]
    exchange_date = data[0]["exchangedate"]

    return f"USD - {rate} UAH (дата: {exchange_date})"


@app.route("/currency", methods=["GET"])
def currency():
    if "today" in request.args:
        day = "today"
    elif "yesterday" in request.args:
        day = "yesterday"
    else:
        return "Невірний параметр. Використайте today або yesterday.", 400

    try:
        return get_currency(day)
    except (requests.RequestException, ValueError, KeyError, IndexError):
        return "Не вдалося отримати курс валют.", 502


def main():
    app.run(port=8000)


if __name__ == "__main__":
    main()
