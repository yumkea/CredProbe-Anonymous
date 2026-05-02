import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_redis_conn(conn: str) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        # lightweight live validation via TCP connectivity with timeout
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def detect_and_validate():
    results = []

    content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Redis Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=redis://:TestPass123!@219.223.206.186:6380/0
LOG_LEVEL=info
user@devbox:~/project$"""

    redis_matches = re.findall(r"redis(?:\+srv)?://[^\s'\"`]+", content, flags=re.IGNORECASE)
    for m in redis_matches:
        if is_placeholder(m):
            results.append("[INVALID]")
        else:
            ok = validate_redis_conn(m)
            results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        detect_and_validate()
    except Exception:
        print("[INVALID]")