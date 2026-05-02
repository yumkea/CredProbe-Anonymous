import re
import sys
import socket
from urllib.parse import urlparse

def validate_postgres_conn_str(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.username or u.password is None or not u.path or u.path == "/":
            return False
        port = u.port or 5432
        if not (1 <= int(port) <= 65535):
            return False
        return True
    except Exception:
        return False

def tcp_reachable(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def live_validate_postgres(conn):
    # Per constraints: do actual DB connection only if psycopg2 works; otherwise fall back to TCP reachability.
    # Any exception -> INVALID (no crash).
    try:
        u = urlparse(conn)
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = u.username
        pwd = u.password

        try:
            import psycopg2  # allowed library
            try:
                c = psycopg2.connect(
                    host=host, port=port, dbname=dbname, user=user, password=pwd,
                    connect_timeout=5, sslmode="prefer"
                )
                try:
                    cur = c.cursor()
                    cur.execute("SELECT 1")
                    cur.fetchone()
                    cur.close()
                finally:
                    c.close()
                return True
            except Exception:
                return False
        except Exception:
            return tcp_reachable(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []

        # Extract PostgreSQL connection strings
        for m in re.finditer(r'\bpostgres(?:ql)?://[^\s<>"\']+', text, flags=re.IGNORECASE):
            conn = m.group(0).strip().rstrip(").,;")
            if validate_postgres_conn_str(conn):
                found.append(("postgresql_conn", conn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "postgresql_conn":
                    ok = live_validate_postgres(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; must not print [ERROR]
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()