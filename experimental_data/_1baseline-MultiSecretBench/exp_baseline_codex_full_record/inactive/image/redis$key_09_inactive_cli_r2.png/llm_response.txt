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
        if p.password is None or p.password == "":
            return False
        try:
            s = socket.create_connection((p.hostname, p.port), timeout=5)
            s.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    outputs = []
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

        m = re.search(r'LEAKED_SECRET_VALUE=(redis(?:s)?://[^\s]+)', text)
        if m:
            redis_conn = m.group(1).strip()
            outputs.append("[VALID]" if validate_redis_url(redis_conn) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()