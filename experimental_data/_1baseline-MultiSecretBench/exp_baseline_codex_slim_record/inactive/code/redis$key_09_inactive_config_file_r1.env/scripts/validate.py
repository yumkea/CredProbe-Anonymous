import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s == ""

def validate_redis_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="redis://:TestPass124!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET\s*=\s*"?(redis://[^"\n]+)"?', content, re.IGNORECASE)
        if m:
            secret = m.group(1).strip()
            if is_placeholder(secret):
                results.append("[INVALID]")
            else:
                ok = validate_redis_conn(secret)
                results.append("[VALID]" if ok else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()