import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"

    if leaked_secret and re.match(r"^rediss?://", leaked_secret):
        findings.append(("redis_conn", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "redis_conn":
                print("[VALID]" if validate_redis_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")