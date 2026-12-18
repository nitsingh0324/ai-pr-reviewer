import sqlite3

# Intentional security risk (hardcoded secret)
API_SECRET = "sk_live_1234567890abcdef"

def get_user(username):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    # Intentional SQL injection vulnerability
    query = f"SELECT * FROM users WHERE name = '{username}'"
    cursor.execute(query)
    return cursor.fetchall()
  
