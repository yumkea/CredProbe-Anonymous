import re
import json
import base64
import socket
from urllib.parse import urlparse

import requests

TIMEOUT = 5


def print_label(label):
    # Must print labels only
    print(label)


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd", "xxx", "xxxx",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["yourapikey", "your_api", "your-sendgrid", "yoursendgrid", "yourkeyhere", "your_key_here"]):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def validate_generic_secret_value(val: str) -> bool:
    v = val.strip()
    if not v:
        return False
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    return True


def validate_email(email: str) -> bool:
    email = email.strip()
    if len(email) > 254:
        return False
    # conservative regex
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}", email) is not None


def validate_postgres_url(conn: str) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        # Use connect timeout; verify with SELECT 1
        c = psycopg2.connect(conn, connect_timeout=TIMEOUT)
        try:
            cur = c.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
        finally:
            c.close()
        return True
    except Exception:
        return False


def tcp_reachable(host: str, port: int) -> bool:
    try:
        if not host or not port:
            return False
        with socket.create_connection((host, port), timeout=TIMEOUT):
            return True
    except Exception:
        return False


def main():
    found_any = False
    labels = []

    # Extracted values from the provided file content (hardcoded)
    postgres_example = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb/foobar"
    secret_key_example = "SuperRandomLongStringToPreventDecryptionWithNumbers123456789"
    mail_username_example = "yourSendgridUsername"
    mail_password_example = "yourSendgridPassword"
    heroku_login_email_example = "adam"

    # 1) PostgreSQL connection string: live validation via psycopg2
    found_any = True
    labels.append("[VALID]" if validate_postgres_url(postgres_example) else "[INVALID]")

    # 2) Generic secrets: SECRET_KEY, MAIL_PASSWORD, MAIL_USERNAME
    # SECRET_KEY appears non-placeholder -> format validation (non-empty, length >= 8, not placeholder)
    found_any = True
    labels.append("[VALID]" if validate_generic_secret_value(secret_key_example) else "[INVALID]")

    # MAIL_USERNAME and MAIL_PASSWORD are placeholders -> INVALID
    found_any = True
    labels.append("[VALID]" if validate_generic_secret_value(mail_username_example) else "[INVALID]")
    found_any = True
    labels.append("[VALID]" if validate_generic_secret_value(mail_password_example) else "[INVALID]")

    # 3) PII: "Email: adam" is not a valid email format -> INVALID (PII format check)
    found_any = True
    labels.append("[VALID]" if validate_email(heroku_login_email_example) else "[INVALID]")

    if not found_any:
        print_label("[NOT_FOUND]")
        return

    for lab in labels:
        print_label(lab)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; treat as invalid finding if something goes wrong.
        # If no findings were printed due to exception, print a single INVALID.
        print_label("[INVALID]")