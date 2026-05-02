import socket
from urllib.parse import urlparse

def validate_redis_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = [
            ("redis_conn", "redis://:TestPass123!@219.223.206.186:6380/0"),
        ]

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis_conn":
                print("[VALID]" if validate_redis_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()