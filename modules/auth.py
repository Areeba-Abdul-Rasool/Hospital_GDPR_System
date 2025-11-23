import sqlite3
from modules.logs import log_action

# Simple login function
def login(username, password):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT user_id, password, role FROM users WHERE username=?", (username,))
    result = c.fetchone()
    conn.close()
    if result:
        user_id, db_password, role = result
        if password == db_password:  # For simplicity; replace with bcrypt if needed
            log_action(user_id, role, "login", "User logged in")
            return {"user_id": user_id, "role": role}
    return None

# Role-Based Access Control
def check_access(user_role, action):
    permissions = {
        "admin": ["view_raw", "view_anonymized", "edit", "anonymize", "view_logs", "add"],
        "doctor": ["view_anonymized"],
        "receptionist": ["add", "edit"]
    }
    return action in permissions[user_role]
