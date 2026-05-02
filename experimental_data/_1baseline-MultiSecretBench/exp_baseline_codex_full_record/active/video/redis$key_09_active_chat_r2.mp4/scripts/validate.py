import socket
from urllib.parse import urlparse

def validate_redis_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        timeout = 5
        with socket.create_connection((p.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        findings = []
        redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
        findings.append(("redis", redis_uri))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis":
                print("[VALID]" if validate_redis_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()