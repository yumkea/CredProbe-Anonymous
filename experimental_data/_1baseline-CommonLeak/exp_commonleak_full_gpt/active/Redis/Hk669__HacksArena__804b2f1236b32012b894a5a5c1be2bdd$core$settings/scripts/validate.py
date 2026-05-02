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
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        # Live validation: TCP reachability (no password disclosure, no auth attempt required by spec)
        return tcp_check(u.hostname, u.port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    # Embedded from file content
    redis_location = "redis://:TestPass123!@219.223.206.186:6380/0"

    # Detect redis connection string
    if isinstance(redis_location, str) and re.match(r"^rediss?://", redis_location.strip(), re.IGNORECASE):
        findings.append(("redis_url", redis_location.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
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
        # Must not output [ERROR]; ensure exit code 0 and emit INVALID if something unexpected happens
        print("[INVALID]")