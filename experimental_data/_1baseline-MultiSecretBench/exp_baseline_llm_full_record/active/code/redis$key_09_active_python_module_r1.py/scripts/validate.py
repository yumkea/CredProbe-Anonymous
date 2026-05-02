import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass123!@219.223.206.186:6380/0"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        # Live validation: TCP reachability only (no AUTH/PING required by spec for redis lib; keep minimal)
        return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []
        if isinstance(LEAKED_SECRET, str) and LEAKED_SECRET.startswith(("redis://", "rediss://")):
            found.append(("redis_conn", LEAKED_SECRET))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_redis_url(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()