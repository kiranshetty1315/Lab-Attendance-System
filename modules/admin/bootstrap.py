# modules/admin/bootstrap.py

from modules.admin.config_provider import (
    admin_credentials_exist,
    app_config_exist
)


SYSTEM_UNINITIALIZED = "UNINITIALIZED"
SYSTEM_READY = "READY"
SYSTEM_INVALID = "INVALID"


def get_system_state() -> str:
    """
    Determine current system state.

    UNINITIALIZED:
        - admin_credentials.json ❌
        - app_config.json ❌

    READY:
        - admin_credentials.json ✅
        - app_config.json ✅

    INVALID:
        - Only one of the above exists
    """

    admin_exists = admin_credentials_exist()
    config_exists = app_config_exist()

    if not admin_exists and not config_exists:
        return SYSTEM_UNINITIALIZED

    if admin_exists and config_exists:
        return SYSTEM_READY

    return SYSTEM_INVALID


def ensure_system_ready():
    """
    Hard guard.
    Raise exception if system is not READY.
    """

    state = get_system_state()

    if state != SYSTEM_READY:
        raise RuntimeError(
            f"System not ready. Current state = {state}"
        )
