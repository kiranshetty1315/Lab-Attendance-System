from openpyxl import load_workbook
from datetime import datetime

def generate_audit_sessions(excel_path: str):
    wb = load_workbook(excel_path)

    # Remove old Audit_Sessions if exists
    if "Audit_Sessions" in wb.sheetnames:
        del wb["Audit_Sessions"]

    audit_ws = wb.create_sheet("Audit_Sessions")
    audit_ws.append([
        "Student_ID",
        "System_Number",
        "Entry_Type",
        "Check_IN",
        "Check_OUT",
        "Duration"
    ])

    sessions = {}  # key → open IN session

    # Read Lecture / Practice / Tutorial sheets
    for sheet_name in ["Lecture", "Practice", "Tutorial"]:
        if sheet_name not in wb.sheetnames:
            continue

        ws = wb[sheet_name]

        for row in ws.iter_rows(min_row=2, values_only=True):
            (
                timestamp,
                student_id,
                _name,
                _branch,
                _section,
                _year,
                system_number,
                scan_type,
                entry_type,
                _device,
                _remarks
            ) = row

            key = (student_id, system_number, entry_type)

            if scan_type == "IN":
                sessions[key] = timestamp

            elif scan_type == "OUT" and key in sessions:
                check_in = sessions.pop(key)
                duration = calculate_duration(check_in, timestamp)

                audit_ws.append([
                    student_id,
                    system_number,
                    entry_type,
                    check_in,
                    timestamp,
                    duration
                ])

    # Handle missing OUT
    for (student_id, system_number, entry_type), check_in in sessions.items():
        audit_ws.append([
            student_id,
            system_number,
            entry_type,
            check_in,
            "MISSING",
            ""
        ])

    wb.save(excel_path)


def calculate_duration(start: str, end: str) -> str:
    fmt = "%H:%M:%S"
    t1 = datetime.strptime(start, fmt)
    t2 = datetime.strptime(end, fmt)
    delta = t2 - t1
    return str(delta)
