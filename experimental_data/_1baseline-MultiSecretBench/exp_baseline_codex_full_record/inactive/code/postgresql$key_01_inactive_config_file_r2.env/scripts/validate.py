import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn_str(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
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
        secrets = re.findall(r'postgres(?:ql)?://[^\s"\'<>]+', content, flags=re.IGNORECASE)
        if not secrets:
            print("[NOT_FOUND]")
            return
        for s in secrets:
            print("[VALID]" if validate_postgres_conn_str(s) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()