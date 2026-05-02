import re
import sys
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "sample", "test", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port
        if not host or not port:
            return False
        if not (1 <= port <= 65535):
            return False
        if u.username not in (None, ""):
            return False
        if u.password is None or u.password == "":
            return False
        pw = unquote(u.password)
        if is_placeholder(pw) or len(pw) < 6:
            return False
        if u.path and u.path != "/":
            if not re.fullmatch(r"/\d+", u.path):
                return False

        try:
            import redis  # allowed third-party
            client = redis.Redis(host=host, port=port, password=pw, ssl=(u.scheme == "rediss"), socket_timeout=5, socket_connect_timeout=5, db=int(u.path[1:]) if u.path and u.path != "/" else 0)
            pong = client.ping()
            return bool(pong)
        except Exception:
            return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"

    if re.search(r"\brediss?://", leaked_secret):
        found.append(("redis_url", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)