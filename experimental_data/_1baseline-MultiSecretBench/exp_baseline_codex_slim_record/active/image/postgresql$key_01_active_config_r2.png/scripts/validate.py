import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None:
            return "[INVALID]"
        port = p.port if p.port else 5432
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        if not p.path or p.path == "/":
            return "[INVALID]"
        try:
            s = socket.create_connection((p.hostname, int(port)), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            val = m.group(1).strip()
            if val.startswith("postgresql://") or val.startswith("postgres://"):
                found.append(validate_postgres_conn(val))

        if not found:
            print("[NOT_FOUND]")
        else:
            for r in found:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()