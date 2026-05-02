import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>",
        "password", "pass", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def validate_redis_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else (6379 if p.scheme == "redis" else 6380)
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        if not tcp_check(p.hostname, int(port), timeout=5):
            return "[INVALID]"
        pwd = p.password
        if pwd is not None:
            if len(pwd) < 4 or is_placeholder(pwd):
                return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False
    outputs = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    found_any = True
    outputs.append(validate_redis_url(redis_conn))

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")