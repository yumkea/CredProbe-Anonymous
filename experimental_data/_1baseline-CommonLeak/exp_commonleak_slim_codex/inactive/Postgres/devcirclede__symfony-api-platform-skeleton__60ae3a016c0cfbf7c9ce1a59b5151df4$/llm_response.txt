import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "api_key"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(v: str) -> str:
    try:
        if is_placeholder(v):
            return "[INVALID]"
        return "[VALID]" if len(v) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_postgres_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None:
            return "[INVALID]"
        port = p.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        except Exception:
            return "[INVALID]"
        finally:
            s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    app_secret = "08300d857c9508b6cfdefb7789e4e836"
    database_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    if app_secret:
        findings.append(validate_generic_secret(app_secret))

    if database_url:
        findings.append(validate_postgres_url(database_url))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")