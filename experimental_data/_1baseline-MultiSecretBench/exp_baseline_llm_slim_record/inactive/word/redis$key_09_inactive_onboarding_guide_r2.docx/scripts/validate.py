import socket
import sys
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(redis_url):
    try:
        u = urlparse(redis_url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host or not (1 <= int(port) <= 65535):
            return False
        # Live-ish validation permitted: TCP connectivity to host:port
        return tcp_check(host, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []

        redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
        found.append(("redis", redis_conn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            try:
                if kind == "redis":
                    ok = validate_redis_url(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Always exit 0 and never output [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    try:
        sys.exit(0)
    except Exception:
        pass