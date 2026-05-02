import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    placeholders = {
        "changeme", "change_me", "changeit", "password", "pass", "passwd", "pwd",
        "yourpassword", "your_password", "yourpass", "your_pass",
        "yourkey", "your_key", "yourkeyhere", "your_key_here",
        "yourapikey", "your_api_key", "your_api_key_here",
        "todo", "tbd", "example", "test", "demo", "sample",
        "xxx", "xxxx", "123456", "abcdef", "<placeholder>", "<your-password>"
    }
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if not val or not val.strip():
        return False
    if is_placeholder(val):
        return False
    return len(val.strip()) >= 8

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        # Live-ish validation: TCP reachability (auth requires psycopg2 and working network/routes).
        # Prefer not to throw; treat unreachable as INVALID.
        return tcp_reachable(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    results = []

    # Extracted from file content
    db_user = "debug_team"
    db_password = "maiforever"
    db_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Validate secrets
    # Username alone not a secret; password is.
    results.append("[VALID]" if validate_generic_secret(db_password) else "[INVALID]")

    # Validate JDBC/DB URL (PostgreSQL)
    results.append("[VALID]" if validate_postgres_url(db_url) else "[INVALID]")

    # If nothing detected (should not happen here), print NOT_FOUND
    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as INVALID for this run
        print("[INVALID]")