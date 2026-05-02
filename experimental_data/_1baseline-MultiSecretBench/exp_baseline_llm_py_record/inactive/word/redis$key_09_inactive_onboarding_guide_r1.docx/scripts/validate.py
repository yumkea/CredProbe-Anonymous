import socket
import sys
from urllib.parse import urlparse

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    p = urlparse(url)
    if p.scheme not in ("redis", "rediss"):
        return False
    if not p.hostname:
        return False
    port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
    if port <= 0 or port > 65535:
        return False
    try:
        with socket.create_connection((p.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []
    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(("redis_conn", redis_conn))

    outputs = []
    for _, val in findings:
        try:
            ok = validate_redis_url(val)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)