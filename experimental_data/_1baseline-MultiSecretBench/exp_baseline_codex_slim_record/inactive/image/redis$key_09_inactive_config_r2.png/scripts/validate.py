import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", "password"
    }
    return s in placeholders

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or len(p.password) == 0:
            return False
        if is_placeholder(p.password):
            return False
        if p.path and not re.fullmatch(r"/\d+", p.path):
            return False

        s = socket.create_connection((p.hostname, port), timeout=5)
        try:
            s.settimeout(5)
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            data = s.recv(1024)
            if data and (b"+PONG" in data or b"-NOAUTH" in data or b"-ERR" in data):
                return True
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    results = []
    leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"

    if leaked_secret:
        ok = validate_redis_url(leaked_secret)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")