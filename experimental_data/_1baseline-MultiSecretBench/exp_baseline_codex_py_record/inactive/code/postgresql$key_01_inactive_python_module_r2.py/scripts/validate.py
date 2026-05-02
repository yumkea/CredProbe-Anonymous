import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None:
            return "[INVALID]"
        port = p.port or 5432
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return "[INVALID]"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, int(port)))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def main():
    try:
        file_content = """import logging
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
        patterns = [
            r"postgresql://[^\s'\"<>]+",
            r"postgres://[^\s'\"<>]+",
        ]
        found = []
        for pat in patterns:
            found.extend(re.findall(pat, file_content))
        uniq = []
        seen = set()
        for v in found:
            if v not in seen:
                seen.add(v)
                uniq.append(v)
        if not uniq:
            print("[NOT_FOUND]")
            return
        for conn in uniq:
            print(validate_postgres_conn(conn))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()