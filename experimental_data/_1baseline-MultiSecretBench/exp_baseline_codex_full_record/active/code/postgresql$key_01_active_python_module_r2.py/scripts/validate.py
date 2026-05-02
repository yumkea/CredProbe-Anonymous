import re
from urllib.parse import urlparse
import psycopg2

def validate_postgres_dsn(dsn: str) -> str:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None or not p.path or len(p.path) <= 1:
            return "[INVALID]"
        dbname = p.path.lstrip("/")
        port = p.port or 5432
        conn = psycopg2.connect(
            host=p.hostname,
            port=port,
            user=p.username,
            password=p.password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return "[VALID]"
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """import logging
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
        dsn_pattern = re.compile(r"\bpostgres(?:ql)?://[^\s'\"<>]+")
        dsns = dsn_pattern.findall(text)
        if not dsns:
            print("[NOT_FOUND]")
            return
        for dsn in dsns:
            print(validate_postgres_dsn(dsn))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()