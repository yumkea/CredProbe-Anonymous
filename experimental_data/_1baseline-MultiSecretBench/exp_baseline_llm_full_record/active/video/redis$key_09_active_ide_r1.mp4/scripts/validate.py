import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass123!@219.223.206.186:6380/0"

def validate_redis_conn(url: str, timeout: float = 5.0) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host or not port:
            return "[INVALID]"
        # Live connectivity check (TCP reachability)
        try:
            with socket.create_connection((host, port), timeout=timeout):
                return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []
        if isinstance(LEAKED_SECRET, str) and LEAKED_SECRET.startswith(("redis://", "rediss://")):
            findings.append(("redis_conn", LEAKED_SECRET))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            print(validate_redis_conn(val))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()