import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else (6379 if u.scheme == "redis" else 6380)
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found = []
    text = """APP_NAME=shadowforge
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
    m = re.search(r'LEAKED_SECRET\s*=\s*"(?P<val>redis(?:s)?://[^"]+)"', text, re.IGNORECASE)
    if m:
        found.append(("redis_url", m.group("val")))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        ok = False
        try:
            if typ == "redis_url":
                ok = validate_redis_url(val)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")