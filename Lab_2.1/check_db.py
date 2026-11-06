import sqlite3

connection = sqlite3.connect("data.db")
cursor = connection.cursor()

cursor.execute("SELECT * FROM messages")

for row in cursor.fetchall():
    print(row)

connection.close()
