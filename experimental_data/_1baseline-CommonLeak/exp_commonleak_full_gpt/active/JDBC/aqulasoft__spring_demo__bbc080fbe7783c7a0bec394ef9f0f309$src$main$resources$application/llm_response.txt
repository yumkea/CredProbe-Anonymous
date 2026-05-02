import re
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
        "yourpassword", "password", "pass", "secret", "token", "apikey", "api_key",
        "example", "test", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "null", "none"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "your-" in v:
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    if not value or not value.strip():
        return False
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_connection(uri: str) -> bool:
    try:
        import psycopg2  # allowed
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not host or not user or password is None:
            return False
        conn = psycopg2.connect(
            host=host, port=port, dbname=dbname, user=user, password=password,
            connect_timeout=5
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
    findings = []

    # Extracted from file content (hardcoded)
    ds_username = "debug_team"
    ds_password = "maiforever"
    ds_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Validate DB URL (live)
    findings.append(("[DB_POSTGRES_URL]", validate_postgres_connection(ds_url)))

    # Validate generic secrets for username/password properties (format/placeholder rules)
    # Username: treat as credential-like; allow shorter but must be non-placeholder and non-empty
    try:
        uname_ok = bool(ds_username.strip()) and (not is_placeholder(ds_username))
    except Exception:
        uname_ok = False
    findings.append(("[GENERIC_USERNAME]", uname_ok))

    findings.append(("[GENERIC_PASSWORD]", validate_generic_secret(ds_password)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid for the attempted validations
        print("[INVALID]")