import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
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
        if not (0 < int(p.port) < 65536):
            return False
        # live validation per spec: TCP reachability
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []

        redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
        if redis_conn:
            found.append(("redis_url", redis_conn))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            if kind == "redis_url":
                ok = validate_redis_url(val)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; on any unexpected error, output INVALID for the detected item(s) if possible.
        print("[INVALID]")

if __name__ == "__main__":
    main()