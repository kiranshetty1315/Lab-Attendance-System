from flask import Blueprint, request, jsonify, render_template, redirect
from modules.admin.auth_service import (
    validate_admin,
    login_admin,
    logout_admin
)
from modules.admin.auth_guard import admin_required
from modules.admin.setup_service import setup_admin_system
from modules.admin.bootstrap import get_system_state, SYSTEM_UNINITIALIZED

from modules.admin.session_store import (
    add_session,
    get_all_sessions,
    deactivate_session
)
from modules.admin.schedule import (
    update_disabled_systems,
    upsert_lab
)
from modules.admin.config_provider import (
    update_lab_config,
    get_lab_config
)
from modules.reports.daily_report import generate_daily_report


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# -------------------------------------------------
# ROOT ROUTE
# -------------------------------------------------

@admin_bp.route("/", methods=["GET"])
def admin_root():
    state = get_system_state()

    if state == SYSTEM_UNINITIALIZED:
        return redirect("/admin/setup")

    return redirect("/admin/login")

# -------------------------------------------------
# UI ROUTES (GET)
# -------------------------------------------------

@admin_bp.route("/setup", methods=["GET"])
def admin_setup_page():
    if get_system_state() != SYSTEM_UNINITIALIZED:
        return redirect("/admin/login")
    return render_template("admin/setup.html")


@admin_bp.route("/login", methods=["GET"])
def admin_login_page():
    if get_system_state() == SYSTEM_UNINITIALIZED:
        return redirect("/admin/setup")
    return render_template("admin/login.html")


@admin_bp.route("/dashboard", methods=["GET"])
@admin_required
def admin_dashboard_page():
    return render_template("admin/dashboard.html")


# -------------------------------------------------
# API ROUTES (POST)
# -------------------------------------------------

@admin_bp.route("/setup", methods=["POST"])
def admin_setup_api():
    if get_system_state() != SYSTEM_UNINITIALIZED:
        return jsonify({
            "status": "ERROR",
            "message": "System already initialized"
        }), 403

    data = request.get_json(silent=True) or {}

    required = [
        "username",
        "password",
        "lab_id",
        "lab_name",
        "total_systems"
    ]

    if not all(k in data for k in required):
        return jsonify({
            "status": "ERROR",
            "message": "Missing setup fields"
        }), 400

    setup_admin_system(
        username=data["username"],
        password=data["password"],
        lab_id=data["lab_id"],
        lab_name=data["lab_name"],
        total_systems=int(data["total_systems"]),
        onedrive_sync_path=data.get("onedrive_sync_path", "")
    )

    return jsonify({
        "status": "SUCCESS",
        "message": "Admin system initialized"
    })


@admin_bp.route("/login", methods=["POST"])
def admin_login_api():
    data = request.get_json(silent=True) or {}

    if not validate_admin(
        data.get("username", ""),
        data.get("password", "")
    ):
        return jsonify({
            "status": "ERROR",
            "message": "Invalid credentials"
        }), 401

    login_admin()

    return jsonify({
        "status": "SUCCESS",
        "message": "Admin logged in"
    })


@admin_bp.route("/logout", methods=["POST"])
@admin_required
def admin_logout():
    logout_admin()
    return jsonify({
        "status": "SUCCESS",
        "message": "Admin logged out"
    })


# -------------------------------------------------
# SESSION MANAGEMENT
# -------------------------------------------------

@admin_bp.route("/sessions", methods=["GET"])
@admin_required
def list_sessions():
    df = get_all_sessions()
    return jsonify(df.to_dict(orient="records"))


@admin_bp.route("/sessions", methods=["POST"])
@admin_required
def create_session():
    data = request.get_json(silent=True) or {}

    required = [
        "lab_id",
        "subject",
        "entry_type",
        "lecturer",
        "start_time",
        "end_time",
        "validity"
    ]

    if not all(k in data for k in required):
        return jsonify({"status": "ERROR"}), 400

    add_session(**data)
    return jsonify({"status": "SUCCESS"})


@admin_bp.route("/sessions/<int:index>/deactivate", methods=["POST"])
@admin_required
def deactivate_session_route(index):
    deactivate_session(index)
    return jsonify({"status": "SUCCESS"})


# -------------------------------------------------
# LAB CONFIGURATION
# -------------------------------------------------

@admin_bp.route("/labs", methods=["POST"])
@admin_required
def create_or_update_lab():
    data = request.get_json(silent=True) or {}

    upsert_lab(
        data["lab_id"],
        int(data["total_systems"])
    )

    return jsonify({"status": "SUCCESS"})


@admin_bp.route("/labs/disable-systems", methods=["POST"])
@admin_required
def disable_systems():
    data = request.get_json(silent=True) or {}

    update_disabled_systems(
        data["lab_id"],
        data["disabled_systems"]
    )

    return jsonify({"status": "SUCCESS"})


@admin_bp.route("/labs/activate", methods=["POST"])
@admin_required
def activate_lab_for_kiosk():
    data = request.get_json(silent=True) or {}

    update_lab_config(
        data["lab_id"],
        int(data["total_systems"])
    )

    return jsonify({"status": "SUCCESS"})


# -------------------------------------------------
# REPORTS
# -------------------------------------------------

@admin_bp.route("/reports/daily", methods=["POST"])
@admin_required
def generate_daily_report_route():
    data = request.get_json(silent=True) or {}
    date_str = data.get("date")

    config = get_lab_config()

    path = generate_daily_report(
        lab_id=config["lab_id"],
        date_str=date_str
    )

    return jsonify({
        "status": "SUCCESS",
        "file": path
    })
