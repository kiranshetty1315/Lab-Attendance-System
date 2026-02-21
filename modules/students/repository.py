#modules\students\repository.py
from openpyxl import Workbook, load_workbook
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MASTER_DIR = os.path.join(BASE_DIR, "data", "master")
MASTER_FILE = os.path.join(MASTER_DIR, "students.xlsx")

HEADERS = [
    "Student ID",
    "Name",
    "Branch",
    "Section",
    "Year",
    "Lab Group",
    "Status"
]


def ensure_master_file():
    os.makedirs(MASTER_DIR, exist_ok=True)

    if not os.path.exists(MASTER_FILE):
        wb = Workbook()
        sheet = wb.active
        sheet.title = "STUDENTS"
        sheet.append(HEADERS)
        wb.save(MASTER_FILE)


def get_student_by_id(student_id: str) -> dict | None:
    ensure_master_file()

    wb = load_workbook(MASTER_FILE, read_only=True)
    sheet = wb["STUDENTS"]

    for row in sheet.iter_rows(min_row=2, values_only=True):
        sid, name, branch, section, year, lab_group, status = row

        if sid == student_id and str(status).strip().lower() == "active":
            return {
                "student_id": sid,
                "name": name,
                "branch": branch,
                "section": section,
                "year": year,
            }


    return None
