import socket
from urllib.parse import urlparse

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        if p.password is None or p.password == "":
            return False
        timeout = 5
        with socket.create_connection((p.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        findings = []
        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(("redis_conn", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis_conn":
                print("[VALID]" if validate_redis_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()