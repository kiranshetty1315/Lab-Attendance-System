import hashlib
from modules.admin.bootstrap import get_system_state, SYSTEM_UNINITIALIZED
from modules.admin.config_provider import (
    write_admin_credentials,
    write_app_config
)


def setup_admin_system(
    username: str,
    password: str,
    lab_id: str,
    lab_name: str,
    total_systems: int,
    onedrive_sync_path: str = ""
):
    if get_system_state() != SYSTEM_UNINITIALIZED:
        raise RuntimeError("System already initialized or invalid")

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    write_admin_credentials(
        username=username,
        password=password_hash
    )

    write_app_config(
        lab_id=lab_id,
        lab_name=lab_name,
        total_systems=total_systems,
        onedrive_sync_path=onedrive_sync_path
    )
