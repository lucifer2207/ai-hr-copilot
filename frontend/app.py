import streamlit as st
import requests
from config import BACKEND_URL

st.set_page_config(page_title="AI HR Copilot", layout="wide")

# -------------------------------
# SESSION STATE INIT
# -------------------------------
if "token" not in st.session_state:
    st.session_state["token"] = None

if "user" not in st.session_state:
    st.session_state["user"] = None

if "messages" not in st.session_state:
    st.session_state["messages"] = []


def auth_headers():
    return {"Authorization": f"Bearer {st.session_state['token']}"}


st.title("🤖 AI HR Copilot")

# =====================================================
# AUTH UI (LOGIN / SIGNUP)
# =====================================================
if not st.session_state["token"]:

    tab1, tab2, tab3 = st.tabs(["Login", "Signup Org (HR)", "Signup User"])

    # ---------------- LOGIN ----------------
    with tab1:
        st.subheader("Login")

        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pw")

        if st.button("Login", key="login_btn"):
            res = requests.post(
                f"{BACKEND_URL}/api/login",
                json={"email": email, "password": password},
            )

            if res.status_code == 200:
                data = res.json()
                st.session_state["token"] = data["access_token"]
                st.session_state["user"] = data
                st.success("✅ Logged in successfully")
                st.rerun()
            else:
                st.error("❌ Invalid credentials")

    # ---------------- SIGNUP ORG ----------------
    with tab2:
        st.subheader("Signup Organisation")

        company = st.text_input("Company name", key="org_company")
        domain = st.text_input("Domain", key="org_domain")
        hr_name = st.text_input("HR name", key="org_hr_name")
        hr_email = st.text_input("HR email", key="org_hr_email")
        pw = st.text_input("Password", type="password", key="org_pw")

        if st.button("Create organisation", key="org_btn"):
            payload = {
                "company_name": company,
                "domain": domain,
                "hr_name": hr_name,
                "hr_email": hr_email,
                "password": pw,
            }

            res = requests.post(f"{BACKEND_URL}/api/signup_org", json=payload)

            if res.status_code == 200:
                data = res.json()
                st.session_state["token"] = data["access_token"]
                st.session_state["user"] = data
                st.success("✅ Organisation created")
                st.rerun()
            else:
                st.error(res.text)

    # ---------------- SIGNUP USER ----------------
    with tab3:
        st.subheader("Signup User")

        name = st.text_input("Name", key="user_name")
        email = st.text_input("Email", key="user_email")
        pw = st.text_input("Password", type="password", key="user_pw")
        company = st.text_input("Company name", key="user_company")
        role = st.selectbox("Role", ["EMPLOYEE", "MANAGER"], key="user_role")

        if st.button("Create user", key="user_btn"):
            payload = {
                "name": name,
                "email": email,
                "password": pw,
                "company_name": company,
                "role": role,
            }

            res = requests.post(f"{BACKEND_URL}/api/signup_user", json=payload)

            if res.status_code == 200:
                data = res.json()
                st.session_state["token"] = data["access_token"]
                st.session_state["user"] = data
                st.success("✅ User created")
                st.rerun()
            else:
                st.error(res.text)

    # Stop app here until login happens
    st.stop()

# =====================================================
# POST LOGIN UI
# =====================================================
user = st.session_state["user"]

st.markdown(
    f"""
👋 **Welcome {user.get('name', '')}!**  
I’m your personalized HR assistant.
"""
)

# ---------------- SIDEBAR ----------------
with st.sidebar:

    st.success(f"{user.get('name')} ({user.get('role')})")

    if st.button("Logout", key="logout_btn"):
        st.session_state["token"] = None
        st.session_state["user"] = None
        st.session_state["messages"] = []
        st.rerun()

    # -------- HR Upload Policy --------
    if user["role"] == "HR":
        st.header("Upload Policy")

        file = st.file_uploader("Upload PDF", type=["pdf"], key="upload_pdf")

        if file:
            res = requests.post(
                f"{BACKEND_URL}/api/upload_document",
                files={"file": file},
                headers=auth_headers(),
            )

            if res.status_code == 200:
                st.success("✅ Uploaded successfully")
            else:
                st.error("❌ Upload failed")

    # -------- Timesheet --------
    st.header("Timesheet")

    hours = st.number_input(
        "Hours",
        min_value=0.0,
        max_value=24.0,
        value=8.0,
        key="ts_hours",
    )

    if st.button("Log today", key="ts_btn"):
        payload = {"message": f"log {hours} hours today"}

        res = requests.post(
            f"{BACKEND_URL}/api/chat",
            json=payload,
            headers=auth_headers(),
        )

        if res.status_code == 200:
            st.success(res.json()["reply"])
        else:
            st.error("❌ Failed")

# =====================================================
# CHAT UI
# =====================================================
st.subheader("Chat")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Ask something…")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    res = requests.post(
        f"{BACKEND_URL}/api/chat",
        json={"message": user_input},
        headers=auth_headers(),
    )

    if res.status_code == 200:
        reply = res.json()["reply"]
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()
    else:
        st.error("❌ Backend error")
