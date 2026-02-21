from typing import Optional, Dict
from datetime import datetime

MIN_SCAN_GAP_SECONDS = 60  # 1 minute


def classify_scan(last_scan: Optional[Dict]) -> Dict:
    # ---------------------------------
    # Time-gap protection
    # ---------------------------------
    if last_scan:
        last_time = last_scan.get("timestamp")

        if last_time:
            # SAFETY GUARD (goes HERE)
            if not isinstance(last_time, datetime):
                return {
                    "status": "REJECTED",
                    "action": None,
                    "message": "Invalid timestamp format in previous scan"
                }

            now = datetime.now()
            diff = (now - last_time).total_seconds()

            if diff < MIN_SCAN_GAP_SECONDS:
                return {
                    "status": "REJECTED",
                    "action": None,
                    "message": "Scan too fast. Please wait 1 minute before scanning again."
                }

    # ---------------------------------
    # Normal IN / OUT logic
    # ---------------------------------
    if last_scan is None:
        return {
            "status": "OK",
            "action": "IN",
            "message": "First scan of the day"
        }

    last_action = last_scan.get("action")

    if last_action == "IN":
        return {
            "status": "OK",
            "action": "OUT",
            "message": "Last scan was IN, marking OUT"
        }

    if last_action == "OUT":
        return {
            "status": "OK",
            "action": "IN",
            "message": "Last scan was OUT, marking IN"
        }

    return {
        "status": "REJECTED",
        "action": None,
        "message": "Invalid scan state"
    }
