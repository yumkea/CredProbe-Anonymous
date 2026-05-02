import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if v.startswith("example") or v.endswith("example"):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        db = 0
        if p.path and p.path != "/":
            m = re.fullmatch(r"/(\d+)", p.path.strip())
            if not m:
                return False
            db = int(m.group(1))
            if db < 0:
                return False
        # Live validation: TCP connectivity to host:port (as specified for DB category)
        return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(("redis_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "redis_url":
                ok = validate_redis_url(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")