from functools import wraps
from flask import jsonify
from modules.admin.auth_service import is_admin_logged_in
from modules.admin.bootstrap import ensure_system_ready


def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            ensure_system_ready()
        except Exception as e:
            return jsonify({
                "status": "ERROR",
                "message": str(e)
            }), 403

        if not is_admin_logged_in():
            return jsonify({
                "status": "ERROR",
                "message": "Admin authentication required"
            }), 401

        return func(*args, **kwargs)

    return wrapper
