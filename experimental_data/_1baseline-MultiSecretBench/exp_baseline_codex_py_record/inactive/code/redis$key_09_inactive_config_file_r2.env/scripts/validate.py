import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "dummy", "sample", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_redis_url(url: str) -> str:
    try:
        if is_placeholder(url):
            return "[INVALID]"
        if not re.match(r"^rediss?://", url):
            return "[INVALID]"
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return "[INVALID]"
        if p.password is None or len(p.password) == 0:
            return "[INVALID]"
        # live connectivity check (timeout required)
        s = socket.create_connection((p.hostname, port), timeout=5)
        try:
            s.close()
        except Exception:
            pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []

        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        if leaked_secret:
            findings.append(validate_redis_url(leaked_secret))

        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()