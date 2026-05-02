import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str) -> bool:
    # Live validation: TCP connectivity to host:port (no creds disclosure, no DB writes)
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        if not host or not (1 <= int(port) <= 65535):
            return False
        with socket.create_connection((host, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    found = []

    content = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
    if m:
        conn = m.group(1).strip()
        if conn:
            found.append(("postgres_conn", conn))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "postgres_conn":
                ok = validate_postgres_conn_str(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; ensure exit code 0
        print("[INVALID]")