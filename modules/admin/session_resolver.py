#modules\admin\session_resolver.py

from datetime import datetime, date
import pandas as pd
from modules.admin.session_store import get_all_sessions


def parse_time(value):
    if pd.isna(value):
        return None

    if isinstance(value, datetime):
        return value.time()

    if hasattr(value, "hour") and hasattr(value, "minute"):
        return value

    value = str(value).strip()

    if len(value.split(":")) == 3:
        return datetime.strptime(value, "%H:%M:%S").time()

    return datetime.strptime(value, "%H:%M").time()


def get_current_session(lab_id: str):
    fallback = {
        "entry_type": "Practice",
        "subject": "",
        "lecturer": ""
    }

    df = get_all_sessions()
    if df.empty:
        return fallback

    now_time = datetime.now().time()
    today = date.today()

    for _, row in df.iterrows():

        # ✅ Active check (robust)
        if str(row["Is_Active"]).upper() not in ("TRUE", "1"):
            continue

        # ✅ Lab match
        if str(row["Lab_ID"]).strip() != str(lab_id).strip():
            continue

        # ✅ Time window (ROBUST FIX)
        start = parse_time(row["Start_Time"])
        end = parse_time(row["End_Time"])

        if not start or not end:
            continue

        if not (start <= now_time < end):
            continue

        # ✅ Validity
        validity = str(row["Validity"]).upper()
        created_on = pd.to_datetime(row["Created_On"]).date()

        if validity == "ONE_DAY" and created_on != today:
            continue

        if validity == "WEEKLY" and created_on.weekday() != today.weekday():
            continue

        # ✅ MATCH FOUND
        return {
            "entry_type": row["Entry_Type"],
            "subject": row["Subject"],
            "lecturer": row["Lecturer"]
        }

    return fallback
