# modules/kiosk/service.py

from typing import Dict

from modules.students.repository import get_student_by_id
from modules.attendance.reader import (
    get_last_student_scan,
    get_system_occupant,
)
from modules.attendance.excel_writer import append_attendance_row
from modules.attendance.constants import DEFAULT_DEVICE
from modules.attendance.classifier import classify_scan

from modules.admin.config_provider import get_lab_config
from modules.admin.schedule import get_disabled_systems
from modules.admin.session_resolver import get_current_session


def process_kiosk_scan(
    student_id: str,
    system_number: str
) -> Dict:

    # ---------------------------------------------------------
    #  Validate system number early
    # ---------------------------------------------------------
    try:
        system_number = str(int(system_number))
    except ValueError:
        return {
            "status": "ERROR",
            "message": "Invalid system number"
        }

    # ---------------------------------------------------------
    #  Resolve lab from backend config
    # ---------------------------------------------------------
    config = get_lab_config()
    lab_id = config["lab_id"]

    # ---------------------------------------------------------
    #  Resolve current session
    # ---------------------------------------------------------
    session = get_current_session(lab_id)

    entry_type = session["entry_type"]
    subject = session["subject"]
    lecturer = session["lecturer"]

    # 🔒 Practice ALWAYS goes to Practice.xlsx
    if entry_type == "Practice":
        subject = "Practice"
        lecturer = ""

    # ---------------------------------------------------------
    #  Block disabled systems EARLY
    # ---------------------------------------------------------
    if int(system_number) in get_disabled_systems(lab_id):
        return {
            "status": "ERROR",
            "message": (
                f"System {system_number} is temporarily disabled. "
                "Please contact lab staff."
            )
        }

    # ---------------------------------------------------------
    #  Resolve student identity (non-blocking)
    # ---------------------------------------------------------
    student = get_student_by_id(student_id)

    name = student.get("name") if student else "UNKNOWN"
    branch = student.get("branch") if student else "UNKNOWN"
    section = student.get("section") if student else "UNKNOWN"
    year = student.get("year") if student else "UNKNOWN"

    # ---------------------------------------------------------
    #  Read last scan for THIS student (GLOBAL)
    # ---------------------------------------------------------
    last_scan = get_last_student_scan(
        lab_id=lab_id,
        student_id=student_id
    )

    # ---------------------------------------------------------
    #  Decide IN / OUT (SINGLE SOURCE OF TRUTH)
    # ---------------------------------------------------------
    if last_scan and last_scan["action"] == "IN":
        decision = {
            "status": "OK",
            "action": "OUT",
            "message": "Last scan was IN, marking OUT"
        }
    else:
        decision = classify_scan(last_scan)

    if decision["status"] != "OK":
        return {
            "status": "ERROR",
            "message": decision["message"]
        }


    # ---------------------------------------------------------
    #  Enforce SAME-SYSTEM checkout rule
    # ---------------------------------------------------------
    if decision["action"] == "OUT" and last_scan:
        last_system = last_scan.get("system_number")
        if last_system and system_number != last_system:
            return {
                "status": "ERROR",
                "message": (
                    f"You checked in on System {last_system}. "
                    "Please check out from the same system."
                )
            }

    
    # ---------------------------------------------------------
    #  System conflict check (ONLY for IN)
    # ---------------------------------------------------------
    if decision["action"] == "IN":
        occupant = get_system_occupant(
            lab_id=lab_id,
            system_number=system_number
        )

        if occupant and occupant != student_id:
            return {
                "status": "ERROR",
                "message": (
                    f"System {system_number} is already in use. "
                    "Please select a different system."
                )
            }


    # ---------------------------------------------------------
    #  Build remarks
    # ---------------------------------------------------------
    remarks = decision["message"]
    if entry_type == "Lecture" and subject:
        remarks = f"{subject} ({lecturer}) | {remarks}"

    # ---------------------------------------------------------
    #  Append attendance row
    # ---------------------------------------------------------
    append_attendance_row(
        lab_id=lab_id,
        subject=subject,
        entry_type=entry_type,
        lecturer=lecturer,
        student_id=student_id,
        name=name,
        branch=branch,
        section=section,
        year=year,
        system_number=system_number,
        scan_type=decision["action"],
        device=DEFAULT_DEVICE,
        remarks=remarks
    )

    # ---------------------------------------------------------
    #  Response
    # ---------------------------------------------------------
    return {
        "status": "SUCCESS",
        "student_id": student_id,
        "name": name,
        "branch": branch,
        "section": section,
        "year": year,
        "lab_id": lab_id,
        "subject": subject,
        "entry_type": entry_type,
        "system_number": system_number,
        "action": decision["action"],
        "message": remarks
    }
