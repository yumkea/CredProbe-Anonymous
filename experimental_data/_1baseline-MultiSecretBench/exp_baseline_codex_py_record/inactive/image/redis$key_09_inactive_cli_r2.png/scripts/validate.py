import re
from urllib.parse import urlparse
import socket

def validate_redis_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.password is None or p.password == "":
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        try:
            s = socket.create_connection((p.hostname, p.port), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Redis Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=redis://:TestPass124!@219.223.206.186:6380/0
LOG_LEVEL=info
user@devbox:~/project$"""
        findings = []

        m = re.search(r'LEAKED_SECRET_VALUE=(redis://[^\s]+)', text)
        if m:
            findings.append(("redis", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, value in findings:
            if typ == "redis":
                print(validate_redis_url(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()