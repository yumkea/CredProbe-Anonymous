import re
import socket
from urllib.parse import urlparse

def validate_redis_uri(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return "[INVALID]"
        # Live validation per spec: TCP connectivity check for Redis endpoint
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((p.hostname, port))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"
    if re.match(r"^rediss?://", leaked_secret.strip(), re.IGNORECASE):
        found.append(("redis_uri", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        if typ == "redis_uri":
            print(validate_redis_uri(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")