from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend.dependencies.auth import get_current_user

from backend.services.intent_service import detect_intent
from backend.services.rag_service import answer_from_documents

from backend.services.leave_service import (
    apply_leave,
    get_leave_history,
)

from backend.services.timesheet_service import (
    log_timesheet,
    get_timesheet_history,
)

from backend.utils.timesheet_utils import extract_timesheet


router = APIRouter()


# =========================
# Request model
# =========================
class ChatRequest(BaseModel):
    message: str


# =========================
# Chat endpoint
# =========================
@router.post("/chat")
def chat(req: ChatRequest, current_user: dict = Depends(get_current_user)):

    user_id = current_user["id"]
    intent = detect_intent(req.message)

    # ---------------- APPLY LEAVE ----------------
    if intent == "apply_leave":
        reply = apply_leave(user_id, req.message)

    # ---------------- LOG TIMESHEET ----------------
    elif intent == "log_timesheet":
        work_date, hours = extract_timesheet(req.message)
        reply = log_timesheet(user_id, work_date, hours)

    # ---------------- TIMESHEET HISTORY ----------------
    elif intent == "timesheet_history":
        history = get_timesheet_history(user_id)

        if not history:
            reply = "No timesheet records found."
        else:
            reply = "\n".join(
                [f"{r['work_date']} → {r['hours']} hours" for r in history]
            )

    # ---------------- LEAVE HISTORY ----------------
    elif intent == "leave_history":
        history = get_leave_history(user_id)

        if not history:
            reply = "No leave history found."
        else:
            reply = "\n".join(
                [f"Leave: {r['leave_date']}" for r in history]
            )

    # ---------------- DOCUMENT QA ----------------
    else:
        reply = answer_from_documents(user_id, req.message)

    return {
        "reply": reply,
        "intent": intent
    }
