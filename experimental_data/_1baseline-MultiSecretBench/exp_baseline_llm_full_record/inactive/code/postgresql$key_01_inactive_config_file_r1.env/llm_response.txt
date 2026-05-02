import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn_str(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        port = u.port
        if port is None:
            port = 5432
        if not (1 <= int(port) <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            leaked = m.group(1).strip()
            if leaked.startswith(("postgresql://", "postgres://")):
                found.append(("postgres_conn", leaked))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "postgres_conn":
                # Live validation requested (psycopg2 connect). If unavailable or connection fails, mark INVALID.
                try:
                    import psycopg2  # type: ignore
                    if not validate_postgres_conn_str(val):
                        print("[INVALID]")
                        continue
                    u = urlparse(val)
                    dbname = (u.path or "").lstrip("/") or None
                    conn = psycopg2.connect(
                        host=u.hostname,
                        port=u.port or 5432,
                        user=u.username,
                        password=u.password,
                        dbname=dbname,
                        connect_timeout=5,
                        sslmode="prefer",
                    )
                    try:
                        cur = conn.cursor()
                        cur.execute("SELECT 1")
                        cur.fetchone()
                        cur.close()
                        print("[VALID]")
                    finally:
                        conn.close()
                except Exception:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)