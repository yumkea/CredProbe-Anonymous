import socket
from urllib.parse import urlparse

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(("redis", redis_conn))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "redis":
                    print("[VALID]" if validate_redis_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")