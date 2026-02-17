from fastapi import APIRouter, Depends
from backend.db import get_connection
from backend.dependencies.auth import get_current_user

router = APIRouter()

@router.get("/users")
def list_users(current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, name, email, role, company_id FROM users WHERE company_id = ?",
        (current_user["company_id"],)
    )

    rows = cur.fetchall()
    conn.close()

    return [dict(row) for row in rows]
