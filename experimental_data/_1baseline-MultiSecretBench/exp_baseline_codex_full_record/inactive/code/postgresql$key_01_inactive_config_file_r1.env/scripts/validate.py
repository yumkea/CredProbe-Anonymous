import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.username or not u.password or not u.hostname or not u.path or len(u.path) <= 1:
            return False
        port = u.port if u.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((u.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            secret = m.group(1).strip()
            if secret.startswith("postgresql://") or secret.startswith("postgres://"):
                found.append(("postgres", secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "postgres":
                print("[VALID]" if validate_postgres_conn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()