import re
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "testing", "sample",
    "password", "pass", "secret", "token", "key", "admin"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    vl = v.lower()
    if vl in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[xX\*]{4,}", v or ""):
        return True
    if "your_" in vl and ("key" in vl or "token" in vl or "secret" in vl or "password" in vl):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_url(url: str) -> bool:
    u = url.strip().strip('"').strip("'")
    p = urlparse(u)
    if p.scheme not in ("redis", "rediss"):
        return False
    if not p.hostname or not p.port:
        return False
    if p.password is None or p.password == "":
        return False
    if is_placeholder(p.password):
        return False
    try:
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    results = []

    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"

    # Detect and validate Redis connection string
    if re.search(r"\brediss?://", leaked_secret):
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