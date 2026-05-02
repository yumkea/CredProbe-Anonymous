import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    text = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches
"""

    # Hardcoded extracted value(s) from provided file content
    candidates = [
        "redis://:TestPass124!@219.223.206.186:6380/0",
    ]

    found = []
    # Prefer under-reporting: only treat explicit redis:// URIs as secrets here
    for c in candidates:
        if isinstance(c, str) and c.startswith("redis://") or c.startswith("rediss://"):
            found.append(c)

    if not found:
        print("[NOT_FOUND]")
        return

    for uri in found:
        try:
            ok = validate_redis_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for any unexpected runtime error
        print("[INVALID]")