import socket
from urllib.parse import urlparse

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
        if not u.hostname:
            return False
        port = u.port or (6379 if u.scheme == "redis" else 6380)
        if port < 1 or port > 65535:
            return False
        if u.username is not None and u.username != "":
            return False
        if u.password is None or u.password == "":
            return False
        if u.path and u.path != "/":
            try:
                db = int(u.path.lstrip("/"))
                if db < 0:
                    return False
            except Exception:
                return False
        if not tcp_check(u.hostname, port, timeout=5.0):
            return False
        return True
    except Exception:
        return False

def main():
    found = []
    # Extracted from provided file content
    found.append("redis://:TestPass123!@219.223.206.186:6380/0")
    found.append("redis://TestPass123!@219.223.206.186:6380/0")

    if not found:
        print("[NOT_FOUND]")
        return

    for item in found:
        try:
            ok = validate_redis_url(item)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass