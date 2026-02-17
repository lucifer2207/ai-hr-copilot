from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.db import get_connection
from backend.services.auth_service import hash_password, verify_password, create_access_token

router = APIRouter()


class OrgSignupRequest(BaseModel):
    company_name: str
    domain: str
    hr_name: str
    hr_email: str
    password: str


class UserSignupRequest(BaseModel):
    name: str
    email: str
    password: str
    company_name: str
    role: str  # EMPLOYEE or MANAGER


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/signup_org")
def signup_org(req: OrgSignupRequest):
    conn = get_connection()
    cur = conn.cursor()

    try:
        # Create company
        cur.execute(
            "INSERT INTO company (name, domain) VALUES (?, ?)",
            (req.company_name, req.domain)
        )
        company_id = cur.lastrowid

        # Create HR user
        hashed_pw = hash_password(req.password)

        cur.execute(
            "INSERT INTO users (company_id, name, email, password, role) VALUES (?, ?, ?, ?, ?)",
            (company_id, req.hr_name, req.hr_email, hashed_pw, "HR")
        )
        user_id = cur.lastrowid

        conn.commit()

    finally:
        conn.close()

    token = create_access_token({"user_id": user_id})

    return {
        "message": "Organisation created successfully",
        "access_token": token,
        "user_id": user_id,
        "company_id": company_id,
        "role": "HR"
    }



@router.post("/signup_user")
def signup_user(req: UserSignupRequest):
    conn = get_connection()
    cur = conn.cursor()

    # Find company
    cur.execute("SELECT id FROM company WHERE name = ?", (req.company_name,))
    row = cur.fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Company not found")

    company_id = row["id"]
    hashed_pw = hash_password(req.password)

    cur.execute(
        "INSERT INTO users (company_id, name, email, password, role) VALUES (?, ?, ?, ?, ?)",
        (company_id, req.name, req.email, hashed_pw, req.role)
    )

    user_id = cur.lastrowid
    conn.commit()
    conn.close()

    token = create_access_token({"user_id": user_id})

    return {
        "message": "User created successfully",
        "access_token": token,
        "user_id": user_id,
        "company_id": company_id,
        "role": req.role
    }


@router.post("/login")
def login(req: LoginRequest):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE email = ?", (req.email,))
    user = cur.fetchone()
    conn.close()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(req.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"user_id": user["id"]})

    return {
        "message": "Login successful",
        "access_token": token,
        "user_id": user["id"],
        "company_id": user["company_id"],
        "role": user["role"],
        "name": user["name"]
    }
