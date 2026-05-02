import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", "password",
        "token", "secret", "apikey"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or len(p.password) == 0:
            return False
        if is_placeholder(p.password):
            return False
        sock = socket.create_connection((p.hostname, port), timeout=5)
        try:
            sock.settimeout(5)
            sock.sendall(b"*1\r\n$4\r\nPING\r\n")
            data = sock.recv(1024)
            return bool(data and (b"+PONG" in data or b"-NOAUTH" in data or b"-WRONGPASS" in data))
        finally:
            sock.close()
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="redis://:TestPass124!@219.223.206.186:6380/0"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(("redis_conn", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "redis_conn":
                print("[VALID]" if validate_redis_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()