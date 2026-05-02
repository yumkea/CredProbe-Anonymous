import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(conn_str):
    # Format parse
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        # Basic credential presence check when password is provided
        if u.username is not None and u.username != "":
            return False  # redis URLs typically use :password@ (empty username)
        if u.password is not None and len(u.password) < 1:
            return False
        # Live validation per guidance: TCP connectivity check (reachable => VALID)
        return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    found_any = False
    labels = []

    # Embedded extracted secret from provided file content
    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"

    # Detect Redis connection string
    if isinstance(redis_conn, str) and re.match(r"^rediss?://", redis_conn.strip()):
        found_any = True
        if validate_redis_url(redis_conn.strip()):
            labels.append("[VALID]")
        else:
            labels.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")