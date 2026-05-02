import re
import sys
from urllib.parse import urlparse, unquote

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
        if not u.hostname or not u.path:
            return False
        dbname = u.path.lstrip("/") if u.path else ""
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        port = u.port or 5432

        conn = psycopg2.connect(
            host=u.hostname,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        file_text = """import logging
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

        findings = []

        for m in re.finditer(r"(?i)\b(postgresql|postgres)://[^\s'\"<>]+", file_text):
            findings.append(m.group(0))

        if not findings:
            print("[NOT_FOUND]")
            return

        for conn in findings:
            ok = validate_postgres_conn_str(conn, timeout=5)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()