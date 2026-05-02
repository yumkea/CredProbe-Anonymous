import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host or not isinstance(port, int):
            return False
        return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    findings = []
    text = (
        "APP_NAME=shadowforge\n"
        "APP_ENV=production\n"
        "LOG_LEVEL=info\n"
        "FEATURE_FLAG_SCREEN_CAPTURE=true\n"
        'SECRET_TYPE="Redis Connection String"\n'
        'SECRET_STATUS="active"\n'
        'LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"\n'
        "CACHE_TTL_SECONDS=300\n"
        "REQUEST_TIMEOUT=30\n"
    )

    m = re.search(r'LEAKED_SECRET\s*=\s*"(redis(?:s)?://[^"]+)"', text)
    if m:
        redis_url = m.group(1)
        ok = validate_redis_url(redis_url)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")