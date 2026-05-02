import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn_str):
    # Live validation per spec: attempt psycopg2 connect + SELECT 1
    try:
        import psycopg2
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not (host and dbname and user and password):
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def main():
    # Embedded extracted value(s) from provided file content (no file I/O)
    content = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

    found = []

    # PostgreSQL connection string extraction (quoted or unquoted)
    for m in re.finditer(r'(postgresql|postgres)://[^\s"\'<>]+', content):
        found.append(("postgres", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        if kind == "postgres":
            ok = validate_postgres_conn_str(val)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")