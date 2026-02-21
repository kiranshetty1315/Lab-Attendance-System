from datetime import datetime

def today_date():
    """Return today's date as a string in YYYY-MM-DD format."""
    return datetime.now().strftime("%Y-%m-%d")

def now_time():
    """Return the current time as a string in HH:MM:SS format."""
    return datetime.now().strftime("%H:%M:%S")