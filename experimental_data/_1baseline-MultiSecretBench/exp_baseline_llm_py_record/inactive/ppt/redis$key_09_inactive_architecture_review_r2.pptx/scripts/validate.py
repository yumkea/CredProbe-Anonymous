import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "yourpassword",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example",
        "test", "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "your ", "replace_me", "replace-me", "replace me", "insert_", "insert-"]):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> str:
    try:
        if not url or not url.startswith(("redis://", "rediss://")):
            return "[INVALID]"
        p = urlparse(url)
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username and is_placeholder(p.username):
            return "[INVALID]"
        if p.password is not None and is_placeholder(p.password):
            return "[INVALID]"
        if p.password is not None and len(p.password) < 1:
            return "[INVALID]"
        if not tcp_check(p.hostname, int(p.port), timeout=5.0):
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass124!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []

        for m in re.finditer(r'\b(rediss?://[^\s"<>]+)', content, flags=re.IGNORECASE):
            val = m.group(1).strip().rstrip(").,;")
            found.append(("redis_url", val))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "redis_url":
                print(validate_redis_url(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()