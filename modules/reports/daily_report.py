# modules/reports/daily_report.py

import os
import pandas as pd
from datetime import datetime

from core.clock import today_date, now_time
from core.paths import BASE_DATA_DIR
from core.report_paths import get_daily_report_file
from modules.admin.config_provider import get_lab_config


# -------------------------------
# Helpers
# -------------------------------

def _get_attendance_files_for_date(date_str: str) -> list[str]:
    """
    Returns all subject attendance Excel files for a given date.
    data/attendance/YYYY-MM-DD/*.xlsx
    """
    date_dir = os.path.join(BASE_DATA_DIR, date_str)

    if not os.path.exists(date_dir):
        return []

    return [
        os.path.join(date_dir, f)
        for f in os.listdir(date_dir)
        if f.endswith(".xlsx")
    ]


def _pair_in_out(rows: list[dict]) -> list[dict]:
    """
    Given ordered scan rows for a student+system,
    pair IN → OUT safely.
    """
    sessions = []
    current_in = None

    for r in rows:
        action = r["action"]

        if action == "IN":
            current_in = r

        elif action == "OUT" and current_in:
            sessions.append({
                "check_in": current_in["timestamp"],
                "check_out": r["timestamp"],
                "remarks": r["remarks"]
            })
            current_in = None

    # Unclosed IN (no OUT)
    if current_in:
        sessions.append({
            "check_in": current_in["timestamp"],
            "check_out": None,
            "remarks": "Missing checkout"
        })

    return sessions


# -------------------------------
# MAIN FUNCTION
# -------------------------------

def generate_daily_report(
    lab_id: str,
    date_str: str | None = None
) -> str:
    """
    Generates daily attendance report for a lab.
    Returns path to generated Excel file.
    """

    if not date_str:
        date_str = today_date()

    config = get_lab_config()
    total_systems = config["total_systems"]

    attendance_files = _get_attendance_files_for_date(date_str)

    if not attendance_files:
        raise RuntimeError("No attendance data found for this date")

    final_rows = []

    # -------------------------------
    # Read raw attendance files
    # -------------------------------
    for file_path in attendance_files:
        subject = os.path.splitext(os.path.basename(file_path))[0]

        try:
            df = pd.read_excel(file_path, sheet_name="Attendance")
        except Exception:
            continue

        if df.empty:
            continue

        df.columns = df.columns.str.strip()

        # Group by Student + System
        grouped = df.groupby(["Student_ID", "System_Number"])

        for (student_id, system_number), group in grouped:
            group = group.sort_values("Timestamp")

            scan_rows = []

            for _, row in group.iterrows():
                try:
                    ts = pd.to_datetime(row["Timestamp"])
                except Exception:
                    continue

                scan_rows.append({
                    "timestamp": ts,
                    "action": str(row["Scan_Type (IN/OUT)"]).strip().upper(),
                    "remarks": row.get("Remarks", ""),
                    "name": row["Name"],
                    "branch": row["Branch"],
                    "section": row["Section"],
                    "year": row["Year"],
                    "entry_type": row["Entry_Type"],
                    "lecturer": row.get("Lecturer", "")
                })

            sessions = _pair_in_out(scan_rows)

            for s in sessions:
                duration = None
                if s["check_out"]:
                    duration = int(
                        (s["check_out"] - s["check_in"]).total_seconds() / 60
                    )

                final_rows.append({
                    "Student_ID": student_id,
                    "Name": scan_rows[0]["name"],
                    "Branch": scan_rows[0]["branch"],
                    "Section": scan_rows[0]["section"],
                    "Year": scan_rows[0]["year"],
                    "Subject": subject,
                    "Entry_Type": scan_rows[0]["entry_type"],
                    "Lecturer": scan_rows[0]["lecturer"],
                    "System_Number": system_number,
                    "Check_In": s["check_in"].strftime("%H:%M:%S"),
                    "Check_Out": (
                        s["check_out"].strftime("%H:%M:%S")
                        if s["check_out"] else ""
                    ),
                    "Duration_Min": duration if duration is not None else "",
                    "Remarks": s["remarks"]
                })

    # -------------------------------
    # Write report Excel
    # -------------------------------
    report_path = get_daily_report_file(lab_id, date_str)

    with pd.ExcelWriter(report_path, engine="openpyxl") as writer:

        # Meta sheet
        meta_df = pd.DataFrame([
            ["Lab_ID", lab_id],
            ["Date", date_str],
            ["Generated_At", now_time()],
            ["Total_Systems", total_systems]
        ], columns=["Field", "Value"])

        meta_df.to_excel(writer, sheet_name="Meta", index=False)

        # Attendance sheet
        attendance_df = pd.DataFrame(final_rows)

        if attendance_df.empty:
            attendance_df = pd.DataFrame(columns=[
                "Student_ID", "Name", "Branch", "Section", "Year",
                "Subject", "Entry_Type", "Lecturer",
                "System_Number", "Check_In", "Check_Out",
                "Duration_Min", "Remarks"
            ])

        attendance_df.to_excel(
            writer,
            sheet_name="Attendance",
            index=False
        )

    return report_path
