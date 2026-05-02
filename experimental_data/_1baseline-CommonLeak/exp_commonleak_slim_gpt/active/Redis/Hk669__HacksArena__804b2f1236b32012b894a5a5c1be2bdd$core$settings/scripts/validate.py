import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.password is None or u.password == "":
            return False
        return tcp_check(u.hostname, u.port, timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    # Embedded secret extracted from file content
    redis_location = "redis://:TestPass123!@219.223.206.186:6380/0"
    if redis_location:
        findings.append(("redis_url", redis_location))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()