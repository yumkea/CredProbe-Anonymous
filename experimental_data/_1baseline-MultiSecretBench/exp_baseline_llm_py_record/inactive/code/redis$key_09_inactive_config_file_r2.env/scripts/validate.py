import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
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
        if not p.hostname or p.port is None:
            return False
        if p.password is None or p.password == "":
            return False
        if not (0 <= p.port <= 65535):
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        return tcp_check(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(("redis_url", redis_conn))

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