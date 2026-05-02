import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "passwd"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(v: str) -> str:
    if not v or is_placeholder(v):
        return "[INVALID]"
    return "[VALID]" if len(v) >= 8 else "[INVALID]"

def validate_postgres_url(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.port or not p.username:
            return "[INVALID]"
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Extracted from provided file content
    username = "debug_team"
    password = "maiforever"
    pg_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Generic secrets
    if username:
        results.append(validate_generic_secret(username))
    if password:
        results.append(validate_generic_secret(password))

    # Database credential / connection string validation
    if pg_url:
        results.append(validate_postgres_url(pg_url))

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