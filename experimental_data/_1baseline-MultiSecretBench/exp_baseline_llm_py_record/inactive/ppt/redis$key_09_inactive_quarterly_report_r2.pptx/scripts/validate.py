import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6379 if u.scheme == "redis" else 6380)
        if not host or not isinstance(port, int):
            return False
        # Live validation per spec: TCP connectivity check via socket (port reachable = VALID)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    text = """Quarterly Report
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass124!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    # Extract Redis connection strings
    for m in re.finditer(r'\b(rediss?://[^\s\'"]+)', text):
        found.append(("redis_conn", m.group(1)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        try:
            if typ == "redis_conn":
                ok = validate_redis_conn_string(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)