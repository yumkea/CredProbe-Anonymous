import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "secret", "token", "api_key", "apikey", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if is_placeholder((p.password or "").strip()):
            return False
        if p.password is None or len(p.password) < 1:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def detect_items(text):
    items = []
    m = re.search(r'LEAKED_SECRET\s*=\s*"?(redis://[^"\n\r]+)"?', text, re.IGNORECASE)
    if m:
        items.append(("redis", m.group(1).strip()))
    return items

if __name__ == "__main__":
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = detect_items(content)
        if not found:
            print("[NOT_FOUND]")
        else:
            for t, v in found:
                if t == "redis":
                    print("[VALID]" if validate_redis_url(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")