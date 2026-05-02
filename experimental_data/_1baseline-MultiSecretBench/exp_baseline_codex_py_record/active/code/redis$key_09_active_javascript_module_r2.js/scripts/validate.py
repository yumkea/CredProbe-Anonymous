import re
import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6379 if p.scheme == "redis" else 6380)
        if not (1 <= int(port) <= 65535):
            return False
        if p.path and p.path != "/":
            if not re.fullmatch(r"/\d+", p.path):
                return False
        # Live validation per requirement fallback: TCP connectivity check with timeout
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, int(port)))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    results = []
    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"

    if leaked_secret:
        if validate_redis_connection_string(leaked_secret):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")