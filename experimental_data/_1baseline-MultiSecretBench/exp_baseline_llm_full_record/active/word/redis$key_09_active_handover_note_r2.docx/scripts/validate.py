import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
        if not host or not isinstance(port, int):
            return False
        if port < 1 or port > 65535:
            return False
        if not tcp_check(host, port, timeout=5):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from provided file content:
    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"

    # Validate Redis connection string: TCP reachability check per requirements
    if redis_conn and isinstance(redis_conn, str):
        found_any = True
        try:
            ok = validate_redis_uri(redis_conn)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid if something unexpected happens.
        print("[INVALID]")