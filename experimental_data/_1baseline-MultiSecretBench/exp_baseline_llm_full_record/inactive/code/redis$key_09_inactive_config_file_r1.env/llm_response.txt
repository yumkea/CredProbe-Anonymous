import re
import socket
from urllib.parse import urlparse

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    u = urlparse(url)
    if u.scheme not in ("redis", "rediss"):
        return False
    if not u.hostname:
        return False
    port = u.port or (6380 if u.scheme == "rediss" else 6379)
    try:
        with socket.create_connection((u.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    text = 'APP_NAME=shadowforge\nSECRET_TYPE="Redis Connection String"\nSECRET_STATUS="inactive"\nLEAKED_SECRET="redis://:TestPass124!@219.223.206.186:6380/0"\nFEATURE_CAPTURE=true\nREQUEST_TIMEOUT=30\n'
    m = re.search(r'LEAKED_SECRET\s*=\s*"(redis(?:s)?://[^"]+)"', text)
    if m:
        found.append(m.group(1))

    if not found:
        print("[NOT_FOUND]")
        return

    for item in found:
        try:
            ok = validate_redis_url(item, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")