import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_redis_url(url: str) -> bool:
    if is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        timeout = 5
        s = socket.create_connection((p.hostname, p.port), timeout=timeout)
        s.settimeout(timeout)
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

        redis_matches = re.findall(r'redis://[^\s"\']+', content)
        for m in redis_matches:
            findings.append(("redis", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "redis":
                print("[VALID]" if validate_redis_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()