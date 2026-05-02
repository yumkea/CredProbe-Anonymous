import socket
import sys
import re
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or u.port is None:
            return False
        if u.username is not None and u.username != "":
            return False
        if u.password is None or u.password == "":
            return False
        if not re.fullmatch(r"\d+", (u.path or "").lstrip("/")) and (u.path not in ("", "/")):
            return False

        # Live validation: TCP connectivity (allowed) + optional Redis PING if library available.
        if not tcp_check(u.hostname, u.port, timeout=5):
            return False

        try:
            import redis  # allowed third-party
            client = redis.Redis(
                host=u.hostname,
                port=u.port,
                password=u.password,
                db=int((u.path or "/0").lstrip("/") or "0"),
                ssl=(u.scheme == "rediss"),
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=False,
            )
            resp = client.ping()
            return bool(resp)
        except Exception:
            # If Redis command fails after TCP reachable, treat as invalid (auth or protocol mismatch).
            return False
    except Exception:
        return False

def main():
    findings = []
    # Extracted from provided file content
    leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(("redis_url", leaked_secret))

    outputs = []
    for kind, val in findings:
        if kind == "redis_url":
            ok = validate_redis_url(val)
            outputs.append("[VALID]" if ok else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)