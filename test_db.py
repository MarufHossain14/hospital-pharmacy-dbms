from db import get_connection

try:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT DATABASE();")
    print("Connected to:", cur.fetchone()[0])
    cur.close()
    conn.close()
except Exception as e:
    print("Error:", e)
