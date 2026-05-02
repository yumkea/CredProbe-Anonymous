import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_redis_conn(conn: str) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        sock = socket.create_connection((p.hostname, p.port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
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
        findings = []
        m = re.search(r'Credential:\s*(redis://[^\s]+)', content, flags=re.IGNORECASE)
        if m:
            findings.append(("redis", m.group(1).strip()))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "redis":
                print("[VALID]" if validate_redis_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()