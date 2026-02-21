# modules/admin/config_provider.py

import os
import json

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

CONFIG_DIR = os.path.join(BASE_DIR, "data", "config")

ADMIN_CREDENTIALS_FILE = os.path.join(
    CONFIG_DIR,
    "admin_credentials.json"
)

APP_CONFIG_FILE = os.path.join(
    CONFIG_DIR,
    "app_config.json"
)


# -----------------------------
#  DEFAULT STRUCTURES (NOT AUTO-WRITTEN)
# -----------------------------
DEFAULT_ADMIN_CREDENTIALS = {
    "username": "",
    "password": ""
}

DEFAULT_APP_CONFIG = {
    "lab_id": "",
    "lab_name": "",
    "total_systems": 0,
    "onedrive_sync_path": ""
}


# -----------------------------
#  FILE EXISTENCE CHECKS
# -----------------------------
def admin_credentials_exist() -> bool:
    return os.path.exists(ADMIN_CREDENTIALS_FILE)


def app_config_exist() -> bool:
    return os.path.exists(APP_CONFIG_FILE)


# -----------------------------
#  READ FUNCTIONS (SAFE)
# -----------------------------
def get_admin_credentials() -> dict:
    if not admin_credentials_exist():
        raise FileNotFoundError("Admin credentials not initialized")

    with open(ADMIN_CREDENTIALS_FILE, "r") as f:
        return json.load(f)


def get_app_config() -> dict:
    if not app_config_exist():
        raise FileNotFoundError("App config not initialized")

    with open(APP_CONFIG_FILE, "r") as f:
        return json.load(f)


# -----------------------------
#  WRITE FUNCTIONS (SETUP ONLY)
# -----------------------------
def write_admin_credentials(username: str, password: str):
    os.makedirs(CONFIG_DIR, exist_ok=True)

    data = {
        "username": username,
        "password": password
    }

    with open(ADMIN_CREDENTIALS_FILE, "w") as f:
        json.dump(data, f, indent=2)


def write_app_config(
    lab_id: str,
    lab_name: str,
    total_systems: int,
    onedrive_sync_path: str
):
    os.makedirs(CONFIG_DIR, exist_ok=True)

    data = {
        "lab_id": lab_id,
        "lab_name": lab_name,
        "total_systems": int(total_systems),
        "onedrive_sync_path": onedrive_sync_path
    }

    with open(APP_CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_lab_config() -> dict:
    """
    Backward-compatible helper.
    Returns lab-related configuration from app_config.json
    """
    return get_app_config()


def update_lab_config(lab_id: str, total_systems: int):
    """
    Update lab_id and total_systems in app_config.json.
    Preserves other fields.
    """
    if not app_config_exist():
        raise FileNotFoundError("App config not initialized")

    with open(APP_CONFIG_FILE, "r") as f:
        data = json.load(f)

    data["lab_id"] = lab_id
    data["total_systems"] = int(total_systems)

    with open(APP_CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=2)
