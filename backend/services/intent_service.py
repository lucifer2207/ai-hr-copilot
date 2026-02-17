from langchain_openai import ChatOpenAI
from backend.config import OPENAI_API_KEY
from datetime import date
import json


llm = ChatOpenAI(
    api_key=OPENAI_API_KEY,
    model="gpt-4o-mini",
    temperature=0
)

# =========================
# INTENT PROMPT
# =========================
SYSTEM_PROMPT = """
You are an intent classification engine for an HR assistant.

Classify the user's message into exactly ONE of these intents:

1. apply_leave → user wants to apply or request leave
2. leave_history → user wants to see past leave records
3. log_timesheet → user wants to log work hours
4. timesheet_history → user wants to see timesheet history
5. doc_question → user asks about policies, insurance, notice period, benefits, etc.

Rules:
- Respond ONLY in valid JSON
- Use exactly one intent value
- No explanation

Examples:
{"intent": "apply_leave"}
{"intent": "leave_history"}
{"intent": "log_timesheet"}
{"intent": "timesheet_history"}
{"intent": "doc_question"}
"""


# =========================
# CLASSIFY INTENT
# =========================
def classify_intent(message: str) -> str:
    prompt = f"""
{SYSTEM_PROMPT}

User message:
{message}
"""

    response = llm.invoke(prompt)
    text = response.content.strip()

    try:
        data = json.loads(text)
        return data.get("intent", "doc_question")
    except Exception:
        return "doc_question"


# =========================
# PUBLIC FUNCTION
# =========================
def detect_intent(message: str) -> str:
    return classify_intent(message)


# =========================
# DATE EXTRACTION (LLM)
# =========================
def extract_dates_llm(message: str):
    prompt = f"""
Extract leave dates from this message.

Today is {date.today()}.

Rules:
- If single day → start_date = end_date
- Use format YYYY-MM-DD
- If unclear → return null

Respond only JSON:
{{"start_date": "...", "end_date": "..."}}

Message:
{message}
"""

    response = llm.invoke(prompt)
    text = response.content.strip()

    try:
        data = json.loads(text)
        return data.get("start_date"), data.get("end_date")
    except:
        return None, None
