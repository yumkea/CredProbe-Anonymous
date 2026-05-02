import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="redis://:TestPass124!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"(redis://[^"]+|rediss://[^"]+)"', content)
        if m:
            findings.append(("redis", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            if t == "redis":
                print("[VALID]" if validate_redis_url(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()