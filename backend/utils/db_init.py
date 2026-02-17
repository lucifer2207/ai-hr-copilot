import sqlite3
from backend.db import DB_PATH

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    with open("backend/models/tables.sql", "r") as f:
        cursor.executescript(f.read())

    conn.commit()
    conn.close()
