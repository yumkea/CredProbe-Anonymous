import re
import socket
from urllib.parse import urlparse

TIMEOUT = 5.0

def tcp_check(host, port, timeout=TIMEOUT):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port
        if not host or not port:
            return False
        if u.path and not re.fullmatch(r"/\d+", u.path):
            return False
        return tcp_check(host, port)
    except Exception:
        return False

def main():
    findings = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(("redis", redis_conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "redis":
                ok = validate_redis_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")