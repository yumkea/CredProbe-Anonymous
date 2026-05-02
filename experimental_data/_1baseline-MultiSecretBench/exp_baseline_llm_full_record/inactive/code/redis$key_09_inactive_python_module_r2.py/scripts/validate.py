import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass124!@219.223.206.186:6380/0"

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("redis", "rediss"):
        return False
    if not p.hostname:
        return False
    port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
    if port <= 0 or port > 65535:
        return False
    if p.path and not re.fullmatch(r"/\d+", p.path):
        return False
    return True

def main():
    results = []
    try:
        candidates = []
        if isinstance(LEAKED_SECRET, str) and LEAKED_SECRET.strip():
            candidates.append(LEAKED_SECRET.strip())

        redis_urls = []
        for c in candidates:
            if c.startswith("redis://") or c.startswith("rediss://"):
                redis_urls.append(c)

        if not redis_urls:
            print("[NOT_FOUND]")
            return

        for ru in redis_urls:
            try:
                if not validate_redis_url(ru):
                    results.append("[INVALID]")
                    continue
                p = urlparse(ru)
                host = p.hostname
                port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
                results.append("[VALID]" if tcp_reachable(host, port, timeout=5.0) else "[INVALID]")
            except Exception:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
            return
        for r in results:
            print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()