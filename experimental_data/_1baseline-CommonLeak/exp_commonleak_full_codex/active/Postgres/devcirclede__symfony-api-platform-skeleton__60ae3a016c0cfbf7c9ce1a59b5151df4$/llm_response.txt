import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_generic_secret(value: str) -> str:
    try:
        if not value or is_placeholder(value):
            return "[INVALID]"
        return "[VALID]" if len(value) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_postgres_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None:
            return "[INVALID]"
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        except Exception:
            return "[INVALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    app_secret = "08300d857c9508b6cfdefb7789e4e836"
    database_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    results.append(validate_generic_secret(app_secret))
    results.append(validate_postgres_url(database_url))

    if results:
        for r in results:
            print(r)
    else:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")