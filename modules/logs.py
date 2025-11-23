import sqlite3
from datetime import datetime

def log_action(user_id, role, action, details):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO logs (user_id, role, action, timestamp, details) VALUES (?, ?, ?, ?, ?)",
        (user_id, role, action, timestamp, details)
    )
    conn.commit()
    conn.close()
