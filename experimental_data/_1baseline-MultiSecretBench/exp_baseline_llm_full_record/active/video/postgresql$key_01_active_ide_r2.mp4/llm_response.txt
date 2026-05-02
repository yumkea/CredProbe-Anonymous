import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
    except Exception:
        return False

    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        dbname = (u.path or "").lstrip("/") or None
        conn = psycopg2.connect(
            dbname=dbname,
            user=u.username,
            password=u.password,
            host=u.hostname,
            port=u.port or 5432,
            connect_timeout=timeout,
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

def main():
    try:
        text = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Database Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
    }
"""

        # Extract postgresql connection strings
        conns = set(re.findall(r"(postgresql://[^\s'\"\\]+)", text, flags=re.IGNORECASE))
        if not conns:
            print("[NOT_FOUND]")
            return

        # Validate each found secret
        any_printed = False
        for conn in sorted(conns):
            any_printed = True
            if validate_postgres_conn(conn):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not any_printed:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; on unexpected error, degrade to INVALID if something was expected,
        # otherwise NOT_FOUND.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()