from datetime import date
from backend.db import get_connection


def log_timesheet(user_id: int, work_date: date, hours: float) -> str:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT company_id FROM users WHERE id = ?
    """, (user_id,))

    row = cur.fetchone()

    if not row:
        conn.close()
        return "User not found."

    company_id = row["company_id"]

    cur.execute("""
        INSERT INTO timesheet (company_id, user_id, work_date, hours)
        VALUES (?, ?, ?, ?)
    """, (company_id, user_id, str(work_date), hours))

    conn.commit()
    conn.close()

    return f"✅ Timesheet logged: {hours} hours on {work_date}"

def get_timesheet_history(user_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT work_date, hours
        FROM timesheet
        WHERE user_id = ?
        ORDER BY work_date DESC
        LIMIT 30
    """, (user_id,))

    rows = cur.fetchall()
    conn.close()

    return rows

