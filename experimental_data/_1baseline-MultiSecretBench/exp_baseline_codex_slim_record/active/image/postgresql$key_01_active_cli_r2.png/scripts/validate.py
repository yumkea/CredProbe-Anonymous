import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn_str(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""
        found = []
        m = re.search(r'LEAKED_SECRET_VALUE=(postgres(?:ql)?://[^\s]+)', content)
        if m:
            found.append(("postgres", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "postgres":
                print("[VALID]" if validate_postgres_conn_str(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()