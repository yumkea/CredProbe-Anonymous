import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass124!@219.223.206.186:6380/0"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_string(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        # Live validation per instructions: TCP connectivity check to host:port
        return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    # Detect Redis connection string
    if re.search(r"\bredis(s)?://", LEAKED_SECRET):
        findings.append(("redis_conn", LEAKED_SECRET))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "redis_conn":
                ok = validate_redis_conn_string(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")