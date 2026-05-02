import socket
import re
from urllib.parse import urlparse

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6379 if p.scheme == "redis" else 6380)
        if not (1 <= int(port) <= 65535):
            return False
        if p.username not in (None, ""):
            return False
        if p.password in (None, ""):
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        with socket.create_connection((p.hostname, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"
    findings.append(("redis_conn", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "redis_conn":
                ok = validate_redis_url(val, timeout=5.0)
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