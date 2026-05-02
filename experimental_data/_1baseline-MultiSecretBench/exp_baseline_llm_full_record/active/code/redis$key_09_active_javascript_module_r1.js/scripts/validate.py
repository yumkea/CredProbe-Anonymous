import socket
import sys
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
        # Basic sanity: password present for redis://:pass@host:port/db
        if p.password is None or len(p.password) < 1:
            return False
        return tcp_check(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def main():
    try:
        findings = []
        leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"
        findings.append(("redis_url", leaked_secret))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, val in findings:
            ok = validate_redis_url(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID as required
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()