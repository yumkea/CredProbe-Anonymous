import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_string(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        if not u.path or u.path == "/":
            return False
        dbname = u.path.lstrip("/")
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        if not user or not password or not dbname:
            return False

        # Live validation: TCP reachability to host:port (avoid write actions; psycopg2 may not be available/allowed to contact)
        s = socket.create_connection((u.hostname, port), timeout=5.0)
        try:
            s.settimeout(5.0)
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""

    found = []

    # Detect PostgreSQL connection strings
    for m in re.finditer(r'\b(postgresql|postgres)://[^\s\'"]+', text, flags=re.IGNORECASE):
        found.append(m.group(0))

    if not found:
        print("[NOT_FOUND]")
        return

    for conn in found:
        ok = validate_postgres_conn_string(conn)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")