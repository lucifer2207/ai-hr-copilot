from datetime import date
from backend.utils.date_utils import extract_date_from_text
from backend.db import get_connection
from backend.services.email_service import send_email


def apply_leave(user_id: int, message: str) -> str:
    start_date, end_date = extract_date_from_text(message)

    if not start_date or not end_date:
        return (
            "Sorry, I could not understand the leave dates.\n"
            "Try: 'Apply leave for tomorrow' or 'Apply leave for 3 days from today'."
        )

    today = date.today()

    if start_date < today:
        return "❌ You cannot apply leave for past dates."

    conn = get_connection()
    cur = conn.cursor()

    # ---- Fetch user + manager ----
    cur.execute("""
        SELECT u.name, u.email, u.company_id,
               m.name AS manager_name, m.email AS manager_email
        FROM users u
        LEFT JOIN users m ON u.manager_id = m.id
        WHERE u.id = ?
    """, (user_id,))

    row = cur.fetchone()

    if not row:
        conn.close()
        return "❌ User not found."

    user_name = row["name"]
    user_email = row["email"]
    company_id = row["company_id"]
    manager_name = row["manager_name"]
    manager_email = row["manager_email"]

    # ---- Insert leave rows ----
    current = start_date
    while current <= end_date:
        cur.execute(
            """
            INSERT INTO leave_request (company_id, user_id, leave_date)
            VALUES (?, ?, ?)
            """,
            (company_id, user_id, str(current))
        )
        current = current.fromordinal(current.toordinal() + 1)

    conn.commit()
    conn.close()

    # ---- Send email if manager exists ----
    if manager_email:
        subject = f"Leave request from {user_name}"
        body = f"""
Hi {manager_name},

{user_name} has applied for leave from {start_date} to {end_date}.

Please review and approve.

– AI HR Copilot
"""
        send_email(
            to_email=manager_email,
            subject=subject,
            body=body
        )

    if start_date == end_date:
        return f"✅ Your leave for {start_date} has been applied and sent to your manager."
    else:
        return f"✅ Your leave from {start_date} to {end_date} has been applied and sent to your manager."

def get_leave_history(user_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT leave_date
        FROM leave_request
        WHERE user_id = ?
        ORDER BY leave_date DESC
        LIMIT 30
    """, (user_id,))

    rows = cur.fetchall()
    conn.close()

    return rows
