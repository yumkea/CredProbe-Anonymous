import socket
import sys
from urllib.parse import urlparse

def validate_redis_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port
        if not host or not port:
            return False
        try:
            sock = socket.create_connection((host, port), timeout=5)
            try:
                sock.settimeout(5)
                # Minimal RESP PING
                sock.sendall(b"*1\r\n$4\r\nPING\r\n")
                data = sock.recv(64)
                if data.startswith(b"+PONG") or data.startswith(b"-NOAUTH") or b"PONG" in data:
                    return True
                # If port is reachable but response is unexpected, still treat as invalid for "usable"
                return False
            finally:
                try:
                    sock.close()
                except Exception:
                    pass
        except Exception:
            return False
    except Exception:
        return False

def main():
    found = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    if "redis://" in redis_conn or "rediss://" in redis_conn:
        found.append(("redis_conn", redis_conn))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in found:
        try:
            ok = validate_redis_url(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass