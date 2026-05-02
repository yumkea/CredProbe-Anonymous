import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "your_api_key_here",
        "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace", "placeholder", "example", "sample"]):
        return True
    return False

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host or port <= 0 or port > 65535:
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        try:
            # TCP reachability only; no AUTH/commands to avoid side effects
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = []

    leaked_secret = 'redis://:TestPass123!@219.223.206.186:6380/0'

    # Detect Redis connection string
    if isinstance(leaked_secret, str) and leaked_secret.strip().lower().startswith(("redis://", "rediss://")):
        found.append(("redis_url", leaked_secret.strip()))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "redis_url":
                # Basic format checks
                if is_placeholder(value) or len(value.strip()) < 10:
                    sys.stdout.write("[INVALID]\n")
                    continue
                ok = validate_redis_url(value, timeout=5.0)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid for any unexpected error
        sys.stdout.write("[INVALID]\n")