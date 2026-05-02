import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username not in (None, ""):
            return False
        if u.password in (None, ""):
            return False
        pwd = unquote(u.password)
        if len(pwd) < 1:
            return False
        if not (u.path == "" or re.fullmatch(r"/\d+", u.path or "")):
            return False

        # Live validation required by spec: TCP reachability check.
        return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    found_any = False

    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"
    found_any = True
    try:
        if validate_redis_url(leaked_secret):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for safety.
        print("[INVALID]")