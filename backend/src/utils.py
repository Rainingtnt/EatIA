from datetime import datetime

# ─── Utility Functions ───────────────────────────────────

def is_future_datetime(date_str: str, time_str: str) -> bool:
    try:
        dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
        return dt > datetime.now()
    except ValueError:
        raise ValueError("Invalid date/time format. Expected date: YYYY-MM-DD, time: HH:MM")
    
def is_future_date(date_str: str) -> bool:
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
        return d >= datetime.now().date()
    except ValueError:
        raise ValueError("Invalid date format. Expected YYYY-MM-DD")