import sqlite3
from flask import Flask, request

app = Flask(__name__)


def save_to_file(text):
    with open("data.txt", "a", encoding="utf-8") as file:
        file.write(text + "\n")


def save_to_database(text):
    connection = sqlite3.connect("data.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            text TEXT
        )
    """)

    cursor.execute(
        "INSERT INTO messages (text) VALUES (?)", (text,)
    )

    connection.commit()
    connection.close()


@app.route("/save/file", methods=["POST"])
def save_file():
    text = request.get_data(as_text=True)

    if not text:
        return "Текст не передано.", 400

    save_to_file(text)
    return "Дані успішно збережено у файл.", 200


@app.route("/save/db", methods=["POST"])
def save_database():
    text = request.get_data(as_text=True)

    if not text:
        return "Текст не передано.", 400

    save_to_database(text)
    return "Дані успішно збережено у базу даних.", 200


def main():
    app.run(port=8000)


if __name__ == "__main__":
    main()
