import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "passwd", "secret", "token", "apikey"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(value: str) -> str:
    try:
        if not value or is_placeholder(value):
            return "[INVALID]"
        return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"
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
        sock = socket.create_connection((p.hostname, port), timeout=5)
        sock.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []
    try:
        # Extracted from provided file content
        datasource_username = "debug_team"
        datasource_password = "maiforever"
        datasource_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

        # Generic secret checks
        results.append(validate_generic_secret(datasource_password))

        # Database credential live-ish validation (network reachability to DB endpoint)
        results.append(validate_postgres_url(datasource_url))

        # Username as potential credential (non-placeholder, non-empty)
        if re.fullmatch(r"[A-Za-z0-9_.-]{3,64}", datasource_username or ""):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")