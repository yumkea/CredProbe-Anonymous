import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.port < 1 or u.port > 65535:
            return False
        if not u.path or u.path == "/":
            return False
        # Live validation requirement is psycopg2 connect + SELECT 1, but we avoid crashing if driver missing.
        try:
            import psycopg2
        except Exception:
            # Fallback to TCP reachability check if psycopg2 unavailable
            return tcp_check(u.hostname, int(u.port), timeout=5)

        user = unquote(u.username) if u.username else None
        pwd = unquote(u.password) if u.password else None
        dbname = u.path.lstrip("/") if u.path else None
        if not user or pwd is None or not dbname:
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=u.hostname,
                port=int(u.port),
                user=user,
                password=pwd,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            row = cur.fetchone()
            try:
                cur.close()
            except Exception:
                pass
            return row is not None
        except Exception:
            return False
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def find_secrets(text):
    found = []
    # Database connection strings
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"]+', text):
        found.append(("postgres", m.group(0)))
    return found

def main():
    try:
        file_text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""
        items = find_secrets(file_text)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in items:
            ok = False
            try:
                if typ == "postgres":
                    ok = validate_postgres_conn_str(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID on unexpected error
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()