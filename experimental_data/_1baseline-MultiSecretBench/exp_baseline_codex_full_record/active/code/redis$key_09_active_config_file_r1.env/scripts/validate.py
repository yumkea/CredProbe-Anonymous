import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "placeholder", "dummy", "sample", "null", "none"
    }
    return s in placeholders or "your_" in s and "_here" in s

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        path = p.path.lstrip("/") if p.path else "0"
        if path and not re.fullmatch(r"\d+", path):
            return False
        timeout = 5
        with socket.create_connection((p.hostname, p.port), timeout=timeout) as s:
            s.settimeout(timeout)
            payload = b"*1\r\n$4\r\nPING\r\n"
            s.sendall(payload)
            data = s.recv(128)
            if data.startswith(b"+PONG") or data.startswith(b"-NOAUTH") or data.startswith(b"-WRONGPASS") or data.startswith(b"-ERR"):
                return True
        return False
    except Exception:
        return False

def main():
    try:
        content = '''APP_NAME=shadowforge
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
'''
        matches = re.findall(r'redis://[^\s"\']+', content)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            ok = validate_redis_url(m)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()