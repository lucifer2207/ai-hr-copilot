from datetime import datetime, timedelta, date
import re
import json
from backend.services.intent_service import llm  # reuse your existing LLM


def extract_date_from_text(text: str):
    text = text.lower()
    today = datetime.today().date()

    # =========================
    # STEP 1 — Try LLM parsing
    # =========================
    prompt = f"""
Extract leave dates from this message.

Today is {today}.

Rules:
- If single day → start_date = end_date
- Use format YYYY-MM-DD
- If unclear → return nulls

Respond only JSON:
{{"start_date": "...", "end_date": "..."}}

Message:
{text}
"""

    try:
        response = llm.invoke(prompt)
        data = json.loads(response.content.strip())

        start = data.get("start_date")
        end = data.get("end_date")

        if start and end:
            return date.fromisoformat(start), date.fromisoformat(end)

    except Exception:
        pass  # fall back to regex

    # =========================
    # STEP 2 — Regex fallback
    # =========================

    # ---- Case 1: tomorrow ----
    if "tomorrow" in text or "tommorrow" in text:
        d = today + timedelta(days=1)
        return d, d

    # ---- Case 2: today ----
    if "today" in text:
        return today, today

    # ---- Case 3: for X days ----
    match = re.search(r"for (\d+) days?", text)
    if match:
        days = int(match.group(1))
        start_date = today
        end_date = today + timedelta(days=days - 1)
        return start_date, end_date

    # ---- Fallback ----
    return None, None
