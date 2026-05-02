import re
import socket
from urllib.parse import urlparse

FILE_TEXT = r"""user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Redis Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=redis://:TestPass124!@219.223.206.186:6380/0
LOG_LEVEL=info
user@devbox:~/project$
"""

def safe_tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        db_ok = True
        if p.path:
            m = re.fullmatch(r"/(\d+)", p.path.strip())
            if not m:
                db_ok = False
        if not db_ok:
            return False
        # Live validation per spec: TCP connectivity check
        return safe_tcp_connect(p.hostname, port, timeout=5)
    except Exception:
        return False

def extract_redis_urls(text):
    urls = set()
    for m in re.finditer(r"\bredis(?:s)?://[^\s'\"`<>]+", text):
        urls.add(m.group(0).strip())
    return list(urls)

def main():
    try:
        findings = []
        redis_urls = extract_redis_urls(FILE_TEXT)
        for u in redis_urls:
            findings.append(("redis_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "redis_url":
                    ok = validate_redis_url(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID to keep exit code 0.
        print("[INVALID]")

if __name__ == "__main__":
    main()