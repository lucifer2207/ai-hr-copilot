import streamlit as st
import requests
from config import BACKEND_URL

st.title("📊 Timesheet History")

token = st.session_state.get("token")

if not token:
    st.warning("Please login first.")
    st.stop()

headers = {"Authorization": f"Bearer {token}"}

res = requests.post(
    f"{BACKEND_URL}/api/chat",
    json={"message": "show my timesheet history"},
    headers=headers
)

if res.status_code == 200:
    st.text(res.json()["reply"])
else:
    st.error("Failed to load history")
