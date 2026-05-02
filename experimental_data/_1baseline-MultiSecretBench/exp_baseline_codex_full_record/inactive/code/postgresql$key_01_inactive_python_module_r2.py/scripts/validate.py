import re
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.path or p.path == "/":
            return False
        if p.username is None or p.password is None:
            return False
        port = p.port if p.port is not None else 5432
        if not (1 <= int(port) <= 65535):
            return False
        if len(p.password) == 0:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """import logging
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
        conn_matches = re.findall(r"(postgresql://[^\s'\"`]+|postgres://[^\s'\"`]+)", content)
        if not conn_matches:
            print("[NOT_FOUND]")
        else:
            for conn in conn_matches:
                print("[VALID]" if validate_postgres_conn(conn) else "[INVALID]")
    except Exception:
        print("[INVALID]")