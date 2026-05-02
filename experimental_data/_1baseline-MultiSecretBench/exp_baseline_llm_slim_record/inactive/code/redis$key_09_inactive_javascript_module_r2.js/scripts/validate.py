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
        if not p.hostname or not p.port:
            return False
        if p.username is not None:
            return False
        if p.password in (None, ""):
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        return tcp_check(p.hostname, int(p.port), timeout=5)
    except Exception:
        return False

def main():
    findings = []
    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(("redis_url", redis_conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "redis_url":
                print("[VALID]" if validate_redis_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()