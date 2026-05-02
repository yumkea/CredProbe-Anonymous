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
        # Live validation allowed: for Redis, try TCP reachability as a minimal "ping" substitute without redis lib.
        # (Full AUTH/PING requires redis library and may hang on non-Redis services; TCP is deterministic with timeout.)
        return tcp_check(p.hostname, int(p.port), timeout=5)
    except Exception:
        return False

def main():
    try:
        findings = []
        redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
        findings.append(("redis_conn", redis_conn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, value in findings:
            ok = validate_redis_url(value)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID per item is not possible here, so print a single INVALID.
        print("[INVALID]")

if __name__ == "__main__":
    main()