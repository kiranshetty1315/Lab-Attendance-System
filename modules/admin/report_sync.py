import os
import shutil

from modules.admin.config_provider import get_lab_config

def sync_reports_to_onedrive(lab_id: str):
    config = get_lab_config()
    onedrive_base = config.get("onedrive_sync_path")

    if not onedrive_base or not os.path.exists(onedrive_base):
        raise RuntimeError("OneDrive path not configured or not found")

    reports_dir = os.path.join("reports", lab_id)
    if not os.path.exists(reports_dir):
        raise RuntimeError("No reports found to sync")

    dest_dir = os.path.join(onedrive_base, lab_id)
    os.makedirs(dest_dir, exist_ok=True)

    for root, _, files in os.walk(reports_dir):
        for file in files:
            if not file.endswith(".xlsx"):
                continue

            src = os.path.join(root, file)
            rel = os.path.relpath(root, reports_dir)
            target_dir = os.path.join(dest_dir, rel)
            os.makedirs(target_dir, exist_ok=True)

            shutil.copy2(src, os.path.join(target_dir, file))
