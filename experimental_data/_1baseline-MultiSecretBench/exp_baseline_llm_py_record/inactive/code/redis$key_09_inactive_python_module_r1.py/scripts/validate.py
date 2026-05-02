import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'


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

def extract_redis_urls(text: str):
    # Conservative: match redis:// or rediss:// until whitespace/quote
    pattern = re.compile(r'(rediss?://[^\s\'"]+)', re.IGNORECASE)
    return list(dict.fromkeys(m.group(1) for m in pattern.finditer(text)))

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_string(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        # Live validation: TCP reachability
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []
        found.extend(extract_redis_urls(FILE_TEXT))

        if not found:
            print("[NOT_FOUND]")
            return

        for item in found:
            ok = validate_redis_conn_string(item)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for any unexpected issue
        print("[INVALID]")

if __name__ == "__main__":
    main()