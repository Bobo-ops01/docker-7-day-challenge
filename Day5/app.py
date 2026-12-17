from flask import Flask
import mysql.connector
import os

app = Flask(__name__)


@app.route("/")
def home():
    try:
        conn = mysql.connector.connect(
            host=os.environ.get("DB_HOST", "database"),
            user=os.environ.get("DB_USER", "root"),
            password=os.environ.get("DB_PASSWORD", "changeme123"),
            database=os.environ.get("DB_NAME", "mydb"),
        )
        cursor = conn.cursor()
        cursor.execute("SELECT 'Connected to MySQL successfully!' AS message")
        result = cursor.fetchone()
        conn.close()
        message = result[0]
    except mysql.connector.Error:
        message = "Database not ready yet"

    return f"""
    <html>
    <body style="font-family:sans-serif; text-align:center; margin-top:80px; background:#eaf4fb;">
        <h1>Python + Docker + MySQL</h1>
        <p style="color:#2980b9; font-size:20px;">{message}</p>
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
