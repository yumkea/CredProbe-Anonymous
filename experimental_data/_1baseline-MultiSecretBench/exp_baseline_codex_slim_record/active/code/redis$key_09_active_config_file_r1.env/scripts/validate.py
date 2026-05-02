import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        pwd = p.password
        if pwd is None or pwd == "" or is_placeholder(pwd):
            return False
        if len(pwd) < 8:
            return False
        db_ok = True
        if p.path and p.path != "/":
            db_ok = bool(re.fullmatch(r"/\d+", p.path))
        if not db_ok:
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
SECRET_STATUS="active"
LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            found.append(m.group(1).strip())

        if not found:
            print("[NOT_FOUND]")
            return

        for secret in found:
            if secret.startswith("redis://") or secret.startswith("rediss://"):
                print("[VALID]" if validate_redis_url(secret) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()