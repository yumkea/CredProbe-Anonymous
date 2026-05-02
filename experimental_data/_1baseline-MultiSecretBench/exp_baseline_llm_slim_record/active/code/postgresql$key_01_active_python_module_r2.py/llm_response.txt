import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn_str(conn_str: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
    except Exception:
        return False

    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = u.username
        password = u.password
        if not host or not user or password is None or not dbname:
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def find_secrets_and_pii(text: str):
    findings = []

    # Database: PostgreSQL URI
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"]+', text):
        findings.append(("postgres_uri", m.group(0)))

    return findings

def main():
    try:
        content = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Database Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""
        findings = find_secrets_and_pii(content)

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            if kind == "postgres_uri":
                ok = validate_postgres_conn_str(value)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; on any unexpected error, output INVALID for safety.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)