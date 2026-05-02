import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'redis://:TestPass123!@219.223.206.186:6380/0'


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

        redis_matches = re.findall(r"redis(?:s)?://[^\s'\"<>]+", text)
        for m in redis_matches:
            found.append(("redis", m))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "redis":
                print("[VALID]" if validate_redis_conn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()