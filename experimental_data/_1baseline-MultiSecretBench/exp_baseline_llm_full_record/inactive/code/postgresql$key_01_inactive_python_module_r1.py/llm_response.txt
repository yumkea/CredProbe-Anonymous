import re
import socket
from urllib.parse import urlparse, unquote

import psycopg2

FILE_TEXT = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Database Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb'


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

TIMEOUT = 5


def extract_postgres_urls(text: str):
    urls = []
    for m in re.finditer(r"\bpostgres(?:ql)?://[^\s'\"<>]+", text):
        urls.append(m.group(0))
    return list(dict.fromkeys(urls))


def validate_postgres_conn_str(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or "postgres"
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        if not host or not user:
            return False

        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
            connect_timeout=TIMEOUT,
            sslmode="prefer",
        )
        try:
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False


def tcp_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=TIMEOUT):
            return True
    except Exception:
        return False


def main():
    found_any = False
    outputs = []

    pg_urls = extract_postgres_urls(FILE_TEXT)
    for url in pg_urls:
        found_any = True
        ok = validate_postgres_conn_str(url)
        if ok:
            outputs.append("[VALID]")
        else:
            # If auth fails or service unreachable, it's not usable -> INVALID
            # (Optional: treat purely unreachable host as INVALID too.)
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