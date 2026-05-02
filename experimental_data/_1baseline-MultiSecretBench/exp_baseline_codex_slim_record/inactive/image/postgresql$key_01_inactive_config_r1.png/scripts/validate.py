import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn_str(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname or not p.path or len(p.path) <= 1:
            return False
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
        if m:
            found.append(m.group(1).strip())

        if not found:
            print("[NOT_FOUND]")
            return

        for secret in found:
            if validate_postgres_conn_str(secret):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()