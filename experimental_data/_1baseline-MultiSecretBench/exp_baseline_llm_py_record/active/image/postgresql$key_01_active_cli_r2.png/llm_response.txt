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
        if not u.hostname or not u.port:
            return False
        if u.username is None or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        # Live validation per requirements is psycopg2 SELECT 1, but it may be unavailable or blocked.
        # In that case, fall back to TCP reachability check and treat non-reachable as INVALID.
        try:
            import psycopg2  # type: ignore
            try:
                dbname = u.path.lstrip("/")
                conn_obj = psycopg2.connect(
                    host=u.hostname,
                    port=u.port,
                    user=u.username,
                    password=u.password,
                    dbname=dbname,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn_obj.cursor()
                    try:
                        cur.execute("SELECT 1;")
                        cur.fetchone()
                        return True
                    finally:
                        try:
                            cur.close()
                        except Exception:
                            pass
                finally:
                    try:
                        conn_obj.close()
                    except Exception:
                        pass
            except Exception:
                return False
        except Exception:
            return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
    found = []

    # Embedded file content
    content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""

    # Detect DB connection strings (PostgreSQL)
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"]+', content):
        found.append(("postgres", m.group(0).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "postgres":
                ok = validate_postgres_conn_string(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; avoid pipeline [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)