# modules/admin/session_store.py

import os
import pandas as pd
from datetime import date

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CONFIG_DIR = os.path.join(BASE_DIR, "data", "config")
SESSIONS_FILE = os.path.join(CONFIG_DIR, "sessions.xlsx")

SESSION_COLUMNS = [
    "Lab_ID",
    "Subject",
    "Entry_Type",     # Lecture / Practice / Tutorial
    "Lecturer",
    "Start_Time",     # HH:MM
    "End_Time",       # HH:MM
    "Validity",       # ONE_DAY / WEEKLY / FOREVER
    "Created_On",     # YYYY-MM-DD
    "Is_Active"       # TRUE / FALSE
]


def ensure_sessions_file():
    """Create sessions.xlsx if missing"""
    os.makedirs(CONFIG_DIR, exist_ok=True)

    if not os.path.exists(SESSIONS_FILE):
        df = pd.DataFrame(columns=SESSION_COLUMNS)
        df.to_excel(SESSIONS_FILE, index=False)


def get_all_sessions():
    ensure_sessions_file()
    return pd.read_excel(SESSIONS_FILE)


def add_session(
    lab_id: str,
    subject: str,
    entry_type: str,
    lecturer: str,
    start_time: str,
    end_time: str,
    validity: str
):
    """Add a new class session"""
    ensure_sessions_file()

    df = pd.read_excel(SESSIONS_FILE)

    new_row = {
        "Lab_ID": lab_id,
        "Subject": subject,
        "Entry_Type": entry_type,
        "Lecturer": lecturer,
        "Start_Time": start_time,
        "End_Time": end_time,
        "Validity": validity,
        "Created_On": date.today().isoformat(),
        "Is_Active": True
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_excel(SESSIONS_FILE, index=False)


def deactivate_session(index: int):
    """Soft delete session"""
    ensure_sessions_file()

    df = pd.read_excel(SESSIONS_FILE)

    if 0 <= index < len(df):
        df.at[index, "Is_Active"] = False
        df.to_excel(SESSIONS_FILE, index=False)


def cleanup_expired_one_day_sessions():
    """Auto-deactivate ONE_DAY sessions created on previous days"""
    ensure_sessions_file()

    df = pd.read_excel(SESSIONS_FILE)
    today = date.today()
    updated = False

    for idx, row in df.iterrows():
        if (
            row["Validity"] == "ONE_DAY"
            and str(row["Is_Active"]).upper() in ("TRUE", "1")
        ):
            created_on = pd.to_datetime(row["Created_On"]).date()
            if created_on != today:
                df.at[idx, "Is_Active"] = False
                updated = True

    if updated:
        df.to_excel(SESSIONS_FILE, index=False)
