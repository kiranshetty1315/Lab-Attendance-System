import hashlib
from flask import session
from modules.admin.config_provider import get_admin_credentials


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def validate_admin(username: str, password: str) -> bool:
    creds = get_admin_credentials()

    return (
        creds["username"] == username
        and creds["password"] == _hash_password(password)
    )


def login_admin():
    session["admin_logged_in"] = True


def logout_admin():
    session.pop("admin_logged_in", None)


def is_admin_logged_in() -> bool:
    return session.get("admin_logged_in") is True
