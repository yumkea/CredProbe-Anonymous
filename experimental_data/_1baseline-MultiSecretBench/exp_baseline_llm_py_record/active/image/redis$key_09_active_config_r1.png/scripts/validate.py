import re
import socket
from urllib.parse import urlparse

CONTENT = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

def extract_redis_urls(text):
    urls = []
    for m in re.finditer(r'(?i)\b(rediss?://[^\s"\'`<>]+)', text):
        urls.append(m.group(1))
    return urls

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        dbpath = p.path or ""
        if dbpath and dbpath != "/":
            if not re.fullmatch(r"/\d+", dbpath):
                return False
        # Live validation (reachability) via TCP connectivity check
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    redis_urls = extract_redis_urls(CONTENT)
    for url in redis_urls:
        found.append(("redis_url", url))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for unexpected top-level errors
        print("[INVALID]")