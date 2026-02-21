# modules/admin/schedule.py

import os
import pandas as pd

# ===============================
# Paths & Constants
# ===============================

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CONFIG_DIR = os.path.join(BASE_DIR, "data", "config")
LAB_CONFIG_FILE = os.path.join(CONFIG_DIR, "labs.xlsx")

LAB_COLUMNS = [
    "lab_id",
    "Total_Systems",
    "Disabled_Systems"   # comma-separated: "5,12"
]

# ===============================
# File Initialization
# ===============================

def ensure_lab_config():
    os.makedirs(CONFIG_DIR, exist_ok=True)

    if not os.path.exists(LAB_CONFIG_FILE):
        df = pd.DataFrame(columns=LAB_COLUMNS)
        df.to_excel(LAB_CONFIG_FILE, index=False)
        return

    # Ensure Disabled_Systems column exists and is string
    df = pd.read_excel(LAB_CONFIG_FILE)

    if "Disabled_Systems" not in df.columns:
        df["Disabled_Systems"] = ""

    df["Disabled_Systems"] = df["Disabled_Systems"].astype(str)

    df.to_excel(LAB_CONFIG_FILE, index=False)


# ===============================
# Lab Read Helpers
# ===============================

def get_all_labs():
    """
    Return all lab configs
    """
    ensure_lab_config()
    return pd.read_excel(LAB_CONFIG_FILE)


def get_total_systems(lab_id: str) -> int | None:
    """
    Return total systems for a lab
    """
    ensure_lab_config()
    df = pd.read_excel(LAB_CONFIG_FILE)

    row = df[df["lab_id"] == lab_id]
    if row.empty:
        return None

    value = row.iloc[0]["Total_Systems"]
    if pd.isna(value):
        return None

    return int(value)

# ===============================
# Disabled System Logic
# ===============================

def get_disabled_systems(lab_id: str) -> list[int]:
    """
    Return list of disabled system numbers for a lab
    """
    ensure_lab_config()
    df = pd.read_excel(
    LAB_CONFIG_FILE,
    dtype={"Disabled_Systems": str})


    row = df[df["lab_id"] == lab_id]
    if row.empty:
        return []

    value = row.iloc[0].get("Disabled_Systems", "")
    if pd.isna(value) or str(value).strip() == "":
        return []

    return [
        int(x.strip())
        for x in str(value).split(",")
        if x.strip().isdigit()
    ]


def update_disabled_systems(lab_id: str, disabled_list: list[int]):
    """
    Update disabled systems list for a lab
    """
    ensure_lab_config()

    df = pd.read_excel(
    LAB_CONFIG_FILE,
    dtype={"Disabled_Systems": str})

    disabled_str = ",".join(map(str, disabled_list))

    if lab_id in df["lab_id"].values:
        df.loc[df["lab_id"] == lab_id, "Disabled_Systems"] = disabled_str
    else:
        # If lab does not exist yet, create it
        df.loc[len(df)] = [
            lab_id,
            None,            # Total_Systems (can be set later)
            disabled_str
        ]

    df.to_excel(LAB_CONFIG_FILE, index=False)

# ===============================
# Lab Upsert (Admin Use)
# ===============================

def upsert_lab(lab_id: str, total_systems: int):
    """
    Create or update a lab configuration
    """
    ensure_lab_config()

    df = pd.read_excel(
    LAB_CONFIG_FILE,
    dtype={"Disabled_Systems": str}
)


    if lab_id in df["lab_id"].values:
        df.loc[df["lab_id"] == lab_id, "Total_Systems"] = total_systems
    else:
        df.loc[len(df)] = [
            lab_id,
            total_systems,
            ""               # Disabled_Systems empty by default
        ]

    df.to_excel(LAB_CONFIG_FILE, index=False)
