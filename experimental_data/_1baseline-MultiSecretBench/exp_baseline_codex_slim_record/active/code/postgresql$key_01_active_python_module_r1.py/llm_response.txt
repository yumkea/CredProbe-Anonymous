import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.path or p.path == "/":
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            s.close()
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
        found = []

        for m in re.finditer(r"(postgresql|postgres)://[^\s'\"<>]+", content):
            found.append(("postgres", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "postgres":
                print(validate_postgres_conn(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()