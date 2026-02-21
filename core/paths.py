# core/paths.py

import os
from core.clock import today_date

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_DATA_DIR = os.path.join(BASE_DIR, "data", "attendance")


def get_daily_subject_file(lab_id: str, subject: str) -> str:
    if not subject.strip():
        raise ValueError("Invalid subject")

    date_dir = os.path.join(
        BASE_DATA_DIR,
        lab_id,
        today_date()
    )
    os.makedirs(date_dir, exist_ok=True)

    safe_subject = subject.replace(" ", "_").upper()
    return os.path.join(date_dir, f"{safe_subject}.xlsx")
