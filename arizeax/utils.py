from datetime import datetime, timezone

def get_current_time():
    return datetime.now(timezone.utc)

def get_today():
    return get_current_time().replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )
