import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return "[INVALID]"
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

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
        results = []
        pg_matches = re.findall(r"(postgresql://[^\s'\"<>]+|postgres://[^\s'\"<>]+)", content)
        for m in pg_matches:
            results.append(validate_postgres_conn(m))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()