import socket
from urllib.parse import urlparse

def validate_redis_uri(uri: str, timeout: float = 5.0) -> bool:
    u = urlparse(uri)
    if u.scheme not in ("redis", "rediss"):
        return False
    if not u.hostname:
        return False
    port = u.port if u.port is not None else (6380 if u.scheme == "rediss" else 6379)
    try:
        with socket.create_connection((u.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []
    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"

    findings.append(("redis_conn", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        try:
            ok = validate_redis_uri(val, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")