import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

THAI_TZ = ZoneInfo('Asia/Bangkok')

DB_PATH = "people_count.db"

def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_conn()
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

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'viewer',
        created_at TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

def save_count(camera, in_count, out_count, current_people):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO count_logs (timestamp, camera, in_count, out_count, current_people)
    VALUES (?, ?, ?, ?, ?)
    """, (
        datetime.now(THAI_TZ).strftime("%Y-%m-%d %H:%M:%S"),
        camera,
        in_count,
        out_count,
        current_people
    ))
    conn.commit()
    conn.close()

def create_user(username, password_hash, role="viewer"):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO users (username, password_hash, role, created_at)
    VALUES (?, ?, ?, ?)
    """, (
        username,
        password_hash,
        role,
        datetime.now(THAI_TZ).strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()

def get_user_by_username(username):
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cur.fetchone()
    conn.close()
    return user

def list_users():
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT id, username, role, created_at FROM users ORDER BY id DESC")
    users = cur.fetchall()
    conn.close()
    return users

def update_user_role(user_id, role):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
    conn.commit()
    conn.close()

def update_user_password(user_id, password_hash):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id))
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

def get_report_summary(date_str):
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
    SELECT
        MAX(in_count) AS total_in,
        MAX(out_count) AS total_out,
        MAX(current_people) AS current_people,
        MAX(current_people) AS peak_people
    FROM count_logs
    WHERE DATE(timestamp) = ?
    """, (date_str,))

    summary = cur.fetchone()

    cur.execute("""
    SELECT
        strftime('%H:00', timestamp) AS hour,
        MAX(in_count) AS in_count,
        MAX(out_count) AS out_count,
        MAX(current_people) AS current_people
    FROM count_logs
    WHERE DATE(timestamp) = ?
    GROUP BY strftime('%H', timestamp)
    ORDER BY hour
    """, (date_str,))

    hourly = cur.fetchall()

    cur.execute("""
    SELECT timestamp, camera, in_count, out_count, current_people
    FROM count_logs
    WHERE DATE(timestamp) = ?
    ORDER BY id DESC
    LIMIT 100
    """, (date_str,))

    logs = cur.fetchall()

    conn.close()

    return summary, hourly, logs
