import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "example", "sample",
        "<placeholder>", "placeholder", "xxx", "xxxx", "password", "pass", "test"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key_here", "your-api-key", "your api key", "replace_me"]):
        return True
    return False

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False

        # TCP reachability check as "live validation"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((p.hostname, port))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def main():
    # Embedded file content
    content = """Quarterly Report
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

    # Detect Redis connection strings
    for m in re.finditer(r'\b(rediss?://[^\s\'"<>]+)', content):
        found.append(("redis_url", m.group(1).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "redis_url":
                if is_placeholder(value):
                    print("[INVALID]")
                else:
                    ok = validate_redis_url(value, timeout=5.0)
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