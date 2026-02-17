import re
from datetime import date, timedelta


def extract_timesheet(text: str):
    text = text.lower()

    # hours
    match = re.search(r"(\d+(?:\.\d+)?)\s*hours?", text)
    hours = float(match.group(1)) if match else 8

    today = date.today()

    if "yesterday" in text:
        work_date = today - timedelta(days=1)
    elif "today" in text:
        work_date = today
    else:
        work_date = today

    return work_date, hours
