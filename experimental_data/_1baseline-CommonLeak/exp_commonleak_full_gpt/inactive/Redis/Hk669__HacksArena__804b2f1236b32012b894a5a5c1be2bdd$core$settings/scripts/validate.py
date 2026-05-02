import base64
import re
import socket
from urllib.parse import urlparse

def safe_print(label: str):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        return
    print(label)

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        # Live connectivity check only (no auth attempt to avoid side effects); reachable => VALID
        return tcp_check(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def main():
    outputs = []

    # Extracted from file:
    redis_location = "redis://:TestPass124!@219.223.206.186:6380/0"

    # Validate Redis connection string (live TCP reachability as required)
    try:
        outputs.append("[VALID]" if validate_redis_url(redis_location) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        safe_print("[NOT_FOUND]")
        return

    for o in outputs:
        safe_print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID rather than raising.
        safe_print("[INVALID]")