import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "placeholder"
    }
    return v in placeholders

def validate_redis_conn(conn: str) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        # live connectivity check with timeout
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def detect_items(text: str):
    items = []
    redis_pattern = re.compile(r'rediss?://[^\s\'"]+')
    for m in redis_pattern.finditer(text):
        items.append(("redis", m.group(0)))
    return items

def main():
    text = """Architecture Review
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
    try:
        findings = detect_items(text)
        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if is_placeholder(value):
                print("[INVALID]")
                continue

            if kind == "redis":
                print("[VALID]" if validate_redis_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()