import os

from flask import Flask
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)


@app.get("/")
def index():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "database"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "changeme123"),
            database=os.getenv("DB_NAME", "mydb"),
            connection_timeout=2,
        )
        connection.close()
        return "Flask app is running and connected to MySQL."
    except Error:
        return "Database not ready yet", 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
