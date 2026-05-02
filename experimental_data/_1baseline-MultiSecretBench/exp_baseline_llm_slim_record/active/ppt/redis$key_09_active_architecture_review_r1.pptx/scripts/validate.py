import re
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "yourkey", "your_key", "your_api_key",
        "your_api_key_here", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "placeholder", "example", "test", "sample", "dummy", "null", "none"
    ]
    if s in placeholders:
        return True
    if "your_" in s or "your-" in s or "replace" in s:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = int(p.port or (6379 if p.scheme == "redis" else 6380))
        if not host or port <= 0 or port > 65535:
            return False

        pwd = p.password
        if pwd is not None:
            pwd = unquote(pwd)
            if is_placeholder(pwd):
                return False

        return tcp_reachable(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    text = """Architecture Review
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass123!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    redis_url = "redis://:TestPass123!@219.223.206.186:6380/0"
    if redis_url in text:
        found.append(("redis_url", redis_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "redis_url":
                print("[VALID]" if validate_redis_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()