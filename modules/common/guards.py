# modules/common/guards.py

from flask import jsonify
from modules.admin.bootstrap import get_system_state, SYSTEM_READY


def require_system_ready():
    state = get_system_state()

    if state != SYSTEM_READY:
        return jsonify({
            "status": "ERROR",
            "message": f"System not ready ({state})"
        }), 403

    return None
