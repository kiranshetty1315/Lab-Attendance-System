# modules/attendance/reader.py

import os
import pandas as pd
from typing import Optional, Dict

from core.clock import today_date
from core.paths import BASE_DATA_DIR


def _get_today_subject_files(lab_id: str) -> list[str]:
    """
    Returns all Excel files for today:
    data/attendance/<lab_id>/YYYY-MM-DD/*.xlsx
    """
    date_dir = os.path.join(BASE_DATA_DIR, lab_id, today_date())

    if not os.path.exists(date_dir):
        return []

    return [
        os.path.join(date_dir, f)
        for f in os.listdir(date_dir)
        if f.endswith(".xlsx")
    ]


def get_last_student_scan(
    lab_id: str,
    student_id: str
) -> Optional[Dict]:
    """
    Returns the MOST RECENT scan of a student
    across ALL subjects for today.
    """

    last_record = None
    last_time = None

    for file_path in _get_today_subject_files(lab_id):
        try:
            df = pd.read_excel(file_path, sheet_name="Attendance")
        except Exception:
            continue

        if df.empty:
            continue

        df.columns = df.columns.str.strip()
        df["Student_ID"] = df["Student_ID"].astype(str)

        rows = df[df["Student_ID"] == str(student_id)]

        for _, row in rows.iterrows():
            try:
                ts = pd.to_datetime(row["Timestamp"])
            except Exception:
                continue

            if last_time is None or ts > last_time:
                last_time = ts
                last_record = {
                    "action": str(row["Scan_Type (IN/OUT)"]).strip().upper(),
                    "timestamp": ts,
                    "system_number": str(row["System_Number"])
                }

    return last_record

# ---------------------------------------------------------
#  Additional helper functions  (currently in not in use)
# ---------------------------------------------------------
def has_active_in_today(lab_id: str, student_id: str) -> bool:
    last_scan = get_last_student_scan(lab_id, student_id)
    if not last_scan:
        return False
    return last_scan["action"] == "IN"



def get_system_occupant(
    lab_id: str,
    system_number: str
) -> Optional[str]:

    for file_path in _get_today_subject_files(lab_id):
        try:
            df = pd.read_excel(file_path, sheet_name="Attendance")
        except Exception:
            continue

        if df.empty:
            continue

        df.columns = df.columns.str.strip()

        last_action = None
        last_student = None

        for _, row in df.iterrows():
            if str(row["System_Number"]) != str(system_number):
                continue

            last_action = str(row["Scan_Type (IN/OUT)"]).strip().upper()
            last_student = str(row["Student_ID"])

        if last_action == "IN":
            return last_student

    return None