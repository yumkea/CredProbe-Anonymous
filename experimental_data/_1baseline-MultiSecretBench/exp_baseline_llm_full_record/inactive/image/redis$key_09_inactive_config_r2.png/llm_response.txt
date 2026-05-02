import re
import socket
from urllib.parse import urlparse

def validate_redis_url(url: str) -> str:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not u.hostname:
            return "[INVALID]"
        port = u.port if u.port else (6380 if u.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return "[INVALID]"
        # Live validation: TCP reachability (no AUTH/commands to avoid side effects)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((u.hostname, port))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Extracted from provided file content
    leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"

    found = []

    # Detect Redis connection string
    if isinstance(leaked_secret, str) and re.match(r"^rediss?://", leaked_secret.strip()):
        found.append(("redis_url", leaked_secret.strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "redis_url":
            print(validate_redis_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")