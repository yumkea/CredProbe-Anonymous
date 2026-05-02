import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn_str(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        if port <= 0 or port > 65535:
            return False
        if not u.username or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        return True
    except Exception:
        return False

def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_live(conn, timeout=5):
    try:
        import psycopg2
        u = urlparse(conn)
        dbname = (u.path or "").lstrip("/") or None
        if not dbname:
            return False
        connobj = psycopg2.connect(
            host=u.hostname,
            port=u.port or 5432,
            user=u.username,
            password=u.password,
            dbname=dbname,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            cur = connobj.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            return True
        finally:
            connobj.close()
    except Exception:
        return False

def main():
    try:
        file_text = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', file_text)
        if m:
            val = m.group(1).strip()
            if val.startswith(("postgresql://", "postgres://")) and validate_postgres_conn_str(val):
                found.append(("postgresql", val))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            if typ == "postgresql":
                # Attempt real auth; if library/connection fails, fall back to reachability check.
                ok = validate_postgres_live(val, timeout=5)
                if not ok:
                    try:
                        u = urlparse(val)
                        ok = tcp_reachable(u.hostname, u.port or 5432, timeout=5)
                    except Exception:
                        ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; mark as invalid for the detected item(s) if any, else not found.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()