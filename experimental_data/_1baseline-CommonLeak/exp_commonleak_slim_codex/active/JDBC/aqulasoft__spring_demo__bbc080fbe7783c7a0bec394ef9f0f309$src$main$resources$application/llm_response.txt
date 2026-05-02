import re
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "password",
    "123456", "admin", "root"
}

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    return s in PLACEHOLDERS or "your_" in s or "placeholder" in s

def validate_generic_secret(value: str) -> bool:
    if not value or is_placeholder(value):
        return False
    return len(value) >= 8

def validate_postgres_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port if p.port else 5432
        if not (1 <= int(port) <= 65535):
            return False
        if not p.path or p.path == "/":
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        username = "debug_team"
        password = "maiforever"
        db_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

        # Generic secret detections from key names
        results.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")

        # DB credential in URL detection
        results.append("[VALID]" if validate_postgres_conn(db_url) else "[INVALID]")

        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")