import os
from core.clock import today_date

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPORT_BASE_DIR = os.path.join(BASE_DIR, "reports")


def get_daily_report_file(lab_id: str, date_str: str | None = None) -> str:
    """
    reports/<LAB_ID>/<YYYY-MM>/<YYYY-MM-DD>.xlsx
    """
    if not date_str:
        date_str = today_date()   # YYYY-MM-DD

    month = date_str[:7]         # YYYY-MM
    lab_dir = os.path.join(REPORT_BASE_DIR, lab_id, month)

    os.makedirs(lab_dir, exist_ok=True)

    return os.path.join(lab_dir, f"{date_str}.xlsx")
