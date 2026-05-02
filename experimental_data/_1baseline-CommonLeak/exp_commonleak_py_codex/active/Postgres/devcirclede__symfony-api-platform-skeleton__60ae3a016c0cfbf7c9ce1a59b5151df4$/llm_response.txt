import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "placeholder", "none", "null"
    }
    if s in placeholders:
        return True
    if "your_" in s or "_here" in s:
        return True
    return False

def validate_generic_secret(v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def validate_postgres_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    labels = []

    app_secret = "08300d857c9508b6cfdefb7789e4e836"
    database_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Generic secret: APP_SECRET
    labels.append("[VALID]" if validate_generic_secret(app_secret) else "[INVALID]")

    # Database credential: PostgreSQL URL (live reachability validation via TCP with timeout)
    labels.append("[VALID]" if validate_postgres_url(database_url) else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for l in labels:
            print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")