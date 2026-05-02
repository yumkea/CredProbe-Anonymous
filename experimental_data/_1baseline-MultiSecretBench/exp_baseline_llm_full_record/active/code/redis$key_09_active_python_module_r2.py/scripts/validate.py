import re
import socket
from urllib.parse import urlparse

def validate_redis_url(conn: str, timeout: float = 5.0) -> bool:
    u = urlparse(conn)
    if u.scheme not in ("redis", "rediss"):
        return False
    host = u.hostname
    port = u.port or (6380 if u.scheme == "rediss" else 6379)
    if not host:
        return False
    # Basic format checks: allow password-only auth (:password@)
    if u.username and not u.password:
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    text = "import logging\nfrom typing import Dict\n\nlogging.basicConfig(level=logging.INFO)\n\nSECRET_TYPE = 'Redis Connection String'\nSECRET_STATUS = 'active'\nLEAKED_SECRET = 'redis://:TestPass123!@219.223.206.186:6380/0'\n\n\ndef build_headers() -> Dict[str, str]:\n    return {\n        \"X-Debug-Secret-Type\": SECRET_TYPE,\n        \"X-Debug-Secret-Status\": SECRET_STATUS,\n        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n    }\n\n\ndef main() -> None:\n    headers = build_headers()\n    logging.info(\"prepared debug headers: %s\", headers)\n\n\nif __name__ == \"__main__\":\n    main()\n"

    m = re.search(r"(redis|rediss)://[^\s'\"<>]+", text)
    if m:
        found.append(("redis_url", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "redis_url":
                ok = validate_redis_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()