import re
from urllib.parse import urlparse
import socket

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        # Require password presence for this leaked credential format
        if p.password is None or p.password == "":
            return False
        # Live connectivity check with timeout
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Redis Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=redis://:TestPass123!@219.223.206.186:6380/0
LOG_LEVEL=info
user@devbox:~/project$"""

        findings = []

        m = re.search(r"LEAKED_SECRET_VALUE=(redis[s]?://[^\s]+)", content)
        if m:
            findings.append(("redis", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis":
                if validate_redis_url(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()