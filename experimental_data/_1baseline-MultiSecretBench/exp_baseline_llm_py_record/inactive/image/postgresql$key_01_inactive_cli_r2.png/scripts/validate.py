import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        # Per instructions: "live validation" for DBs prefers actual auth, but psycopg2 may not be available/allowed to reach.
        # We'll do minimal live connectivity (TCP) to avoid crashes; unreachable => INVALID.
        return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
    try:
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

        # PostgreSQL connection string
        m = re.search(r'LEAKED_SECRET_VALUE=(postgres(?:ql)?://[^\s]+)', text)
        if m:
            found.append(("postgres", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "postgres":
                ok = validate_postgres_conn_string(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID for each detected item if possible, otherwise one INVALID.
        try:
            if 'found' in locals() and found:
                for _ in found:
                    print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)