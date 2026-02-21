# modules/attendance/excel_writer.py

import os
from openpyxl import Workbook, load_workbook

from core.clock import now_time, today_date
from core.paths import get_daily_subject_file
from modules.attendance.constants import DEFAULT_DEVICE
from modules.admin.config_provider import get_lab_config


META_HEADERS = [
    "Date",
    "Lab_ID",
    "Subject",
    "Entry_Type",
    "Lecturer",
    "Total_Systems",
    "Notes",
]

ATTENDANCE_HEADERS = [
    "Timestamp",
    "Student_ID",
    "Name",
    "Branch",
    "Section",
    "Year",
    "System_Number",
    "Scan_Type (IN/OUT)",
    "Entry_Type",
    "Device",
    "Remarks"
]


def write_meta_if_empty(
    wb,
    lab_id: str,
    subject: str,
    entry_type: str,
    lecturer: str,
    total_systems: int
):
    meta_ws = wb["Meta"]

    if meta_ws.max_row > 1:
        return

    meta_ws.append([
        today_date(),
        lab_id,
        subject,
        entry_type,
        lecturer,
        total_systems,
        ""
    ])



def create_workbook_if_missing(lab_id: str, subject: str):
    file_path = get_daily_subject_file(lab_id, subject)


    if os.path.exists(file_path):
        return

    wb = Workbook()

    meta_ws = wb.active
    meta_ws.title = "Meta"
    meta_ws.append(META_HEADERS)

    ws = wb.create_sheet(title="Attendance")
    ws.append(ATTENDANCE_HEADERS)

    wb.save(file_path)


def load_or_create_workbook(lab_id: str, subject: str) -> Workbook:
    create_workbook_if_missing(lab_id, subject)
    return load_workbook(get_daily_subject_file(lab_id, subject))


def append_attendance_row(
    lab_id: str,
    subject: str,
    entry_type: str,
    lecturer: str,
    student_id: str,
    name: str,
    branch: str,
    section: str,
    year: str,
    system_number: str,
    scan_type: str,
    device: str = DEFAULT_DEVICE,
    remarks: str = ""
):
    if not subject or not subject.strip():
        raise RuntimeError("Subject is empty. Cannot create attendance file.")

    config = get_lab_config()
    total_systems = config["total_systems"]

    wb = load_or_create_workbook(lab_id, subject)

    write_meta_if_empty(
        wb=wb,
        lab_id=lab_id,
        subject=subject,
        entry_type=entry_type,
        lecturer=lecturer,
        total_systems=total_systems
    )

    ws = wb["Attendance"]

    ws.append([
        now_time(),
        student_id,
        name,
        branch,
        section,
        year,
        system_number,
        scan_type,
        entry_type,
        device,
        remarks
    ])
    wb.save(get_daily_subject_file(lab_id, subject))
    

