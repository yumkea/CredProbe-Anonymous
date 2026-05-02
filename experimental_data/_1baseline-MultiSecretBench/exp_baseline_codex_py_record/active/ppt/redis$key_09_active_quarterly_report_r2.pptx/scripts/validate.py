import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return v in placeholders

def validate_redis_conn(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (6380 if u.scheme == "rediss" else 6379)
        with socket.create_connection((u.hostname, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    try:
        findings = []

        text = """Quarterly Report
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

        m = re.search(r'Credential:\s*(redis://[^\s]+)', text, re.IGNORECASE)
        if m:
            redis_conn = m.group(1).strip()
            findings.append(("redis", redis_conn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if is_placeholder(value):
                print("[INVALID]")
                continue
            if ftype == "redis":
                print("[VALID]" if validate_redis_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()