import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower().strip('"').strip("'")
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", ""
    }
    return v in placeholders

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        db = p.path.lstrip("/") if p.path else "0"
        if db and not re.fullmatch(r"\d+", db):
            return False
        return True
    except Exception:
        return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        results = []

        if leaked_secret and validate_redis_url(leaked_secret):
            p = urlparse(leaked_secret)
            host = p.hostname
            port = p.port if p.port else 6379
            if tcp_connect(host, port, timeout=5.0):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()