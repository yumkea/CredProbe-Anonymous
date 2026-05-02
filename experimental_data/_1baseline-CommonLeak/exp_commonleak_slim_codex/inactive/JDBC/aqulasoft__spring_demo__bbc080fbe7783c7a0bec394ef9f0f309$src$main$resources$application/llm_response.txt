import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "secret", "apikey", "api_key", "token", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(v):
    try:
        if is_placeholder(v):
            return "[INVALID]"
        return "[VALID]" if len(v.strip()) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_postgres_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return "[INVALID]"
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    username = "debug_team"
    password = "maiforever"
    pg_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Generic secret detections from key names
    results.append(validate_generic_secret(password))
    # Username is credential-like but not a secret; skip strict secret validation.

    # Database credential validation
    results.append(validate_postgres_url(pg_url))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print("[INVALID]")
            else:
                print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")