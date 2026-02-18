import sqlite3
from datetime import datetime, timedelta

DB_NAME = "database.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Table for users, their join date, and premium status
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY, 
                  join_date TEXT, 
                  is_premium INTEGER DEFAULT 0)''')
    conn.commit()
    conn.close()

def check_user_status(user_id):
    """
    Returns: 
    'premium' if paid, 
    'trial' if within 24 hours, 
    'expired' if trial over and not paid.
    """
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT join_date, is_premium FROM users WHERE user_id=?", (user_id,))
    result = c.fetchone()
    
    if not result:
        # New user: Start 24h trial
        join_date = datetime.now().isoformat()
        c.execute("INSERT INTO users (user_id, join_date) VALUES (?, ?)", (user_id, join_date))
        conn.commit()
        conn.close()
        return "trial"

    join_date_str, is_premium = result
    conn.close()

    if is_premium:
        return "premium"

    # Check if 24 hours have passed
    join_date = datetime.fromisoformat(join_date_str)
    if datetime.now() < join_date + timedelta(hours=24):
        return "trial"
    
    return "expired"

def set_premium(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE users SET is_premium=1 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()

# Initialize the DB when this script is imported
init_db()
