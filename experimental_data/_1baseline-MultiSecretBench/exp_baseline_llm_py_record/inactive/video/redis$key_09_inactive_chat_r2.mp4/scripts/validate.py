import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        # Live check: TCP connectivity only (safe, no auth attempt required by spec for redis)
        return tcp_check(u.hostname, u.port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        text = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches
"""

        # Extract redis connection strings
        redis_urls = set(re.findall(r'\bredis(?:s)?://[^\s`\'"]+\b', text + r"""
redis://:TestPass124!@219.223.206.186:6380/0
redis://:TestPass124!@219.223.206.186:6380/0
redis://:TestPass124!@219.223.206.186:6380/0
redis://:TestPass124!@219.223.206.186:6380/0
"""))

        found_any = False
        for ru in sorted(redis_urls):
            found_any = True
            ok = validate_redis_conn(ru)
            print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()