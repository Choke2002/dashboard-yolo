import sqlite3
from datetime import datetime

DB_PATH = "people_count.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS count_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        camera TEXT,
        in_count INTEGER,
        out_count INTEGER,
        current_people INTEGER
    )
    """)

    conn.commit()
    conn.close()

def save_count(camera, in_count, out_count, current_people):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO count_logs 
    (timestamp, camera, in_count, out_count, current_people)
    VALUES (?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        camera,
        in_count,
        out_count,
        current_people
    ))

    conn.commit()
    conn.close()
