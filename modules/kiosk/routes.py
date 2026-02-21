# modules/kiosk/routes.py

from flask import Blueprint, request, jsonify, render_template
from modules.kiosk.service import process_kiosk_scan


# Blueprint
kiosk_bp = Blueprint("kiosk", __name__)


@kiosk_bp.route("/", methods=["GET"])
def kiosk_ui():
    """
    Serve kiosk UI
    """
    return render_template("kiosk.html")


@kiosk_bp.route("/scan", methods=["POST"])
def kiosk_scan():
    """
    KIOSK scan endpoint

    Expects JSON:
    {
        "student_id": "...",
        "system_number": "..."
    }

    All decisions are made by backend.
    """

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "status": "ERROR",
            "message": "Invalid or missing JSON payload"
        }), 400

    student_id = data.get("student_id")
    system_number = data.get("system_number")

    # Basic validation (kiosk inputs ONLY)
    if not student_id or not system_number:
        return jsonify({
            "status": "ERROR",
            "message": "student_id and system_number are required"
        }), 400

    # Process scan via service layer
    result = process_kiosk_scan(
        student_id=student_id,
        system_number=system_number
    )

    status_code = 200 if result["status"] == "SUCCESS" else 400
    return jsonify(result), status_code
