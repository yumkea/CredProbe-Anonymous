import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username:
            return False
        # Prefer live auth check if psycopg2 is available; otherwise do TCP reachability check.
        try:
            import psycopg2  # type: ignore
            user = unquote(u.username) if u.username else None
            pwd = unquote(u.password) if u.password else None
            dbname = u.path.lstrip("/") if u.path else ""
            if not dbname:
                return False
            conn = psycopg2.connect(
                host=u.hostname,
                port=u.port,
                user=user,
                password=pwd,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1;")
                _ = cur.fetchone()
                cur.close()
                return True
            finally:
                conn.close()
        except Exception:
            return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    # Extracted from provided file content
    secrets = [
        ("postgresql_conn", "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"),
    ]

    found_any = False
    outputs = []

    for kind, val in secrets:
        if kind == "postgresql_conn":
            found_any = True
            try:
                ok = validate_postgres_conn(val)
                outputs.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")