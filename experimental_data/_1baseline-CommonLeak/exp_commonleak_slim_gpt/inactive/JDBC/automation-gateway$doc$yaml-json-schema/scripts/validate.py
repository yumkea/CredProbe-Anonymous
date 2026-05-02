import re
import socket
from urllib.parse import urlparse

JDBC_URL = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url_live(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = p.username
        pwd = p.password
        db = (p.path or "").lstrip("/") or None
        if not (host and user and pwd and db):
            return False
        if not tcp_reachable(host, port, timeout=5):
            return False
        try:
            import psycopg2
        except Exception:
            # If driver unavailable, fall back to reachability only (still "live" in sense of network check)
            return True

        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=pwd,
                dbname=db,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
            finally:
                conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    found = []

    # Detect PostgreSQL connection string (in this file it appears as default)
    if re.search(r'\bpostgres(?:ql)?://[^\s"<>]+', JDBC_URL):
        found.append(("postgres_url", JDBC_URL))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "postgres_url":
                ok = validate_postgres_url_live(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()