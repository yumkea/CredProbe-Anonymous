import re
import socket
from urllib.parse import urlparse

def validate_generic_secret(value):
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "null", "none", ""
    }
    v = (value or "").strip()
    if len(v) < 8:
        return False
    if v.lower() in placeholders:
        return False
    return True

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, int(p.port)))
            return True
        finally:
            s.close()
    except Exception:
        return False

def main():
    results = []

    username = "debug_team"
    password = "maiforever"
    pg_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Detected secrets:
    # 1) spring.datasource.username
    # 2) spring.datasource.password
    # 3) spring.datasource.url with embedded DB credentials

    results.append("[VALID]" if validate_generic_secret(username) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")
    results.append("[VALID]" if validate_postgres_conn(pg_url) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")