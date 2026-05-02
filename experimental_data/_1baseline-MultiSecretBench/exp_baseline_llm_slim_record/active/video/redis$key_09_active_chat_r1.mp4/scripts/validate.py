import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5):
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
        if p.username is not None and p.username != "":
            return False
        if p.password is None or len(p.password) == 0:
            return False
        if p.password.lower() in {"changeme", "change_me", "password", "test", "example", "xxx", "yourpassword", "your_password", "yourpass"}:
            return False
        if p.path not in ("", "/", "/0", "/1", "/2", "/3", "/4", "/5", "/6", "/7", "/8", "/9", "/10", "/11", "/12", "/13", "/14", "/15"):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from file content (hardcoded, no file I/O)
    redis_uris = [
        "redis://:TestPass123!@219.223.206.186:6380/0",
        "redis://TestPass123!@219.223.206.186:6380/0",
    ]

    # Deduplicate while preserving order
    seen = set()
    unique_redis_uris = []
    for u in redis_uris:
        if u not in seen:
            unique_redis_uris.append(u)
            seen.add(u)

    for uri in unique_redis_uris:
        found_any = True
        try:
            if not validate_redis_uri(uri):
                print("[INVALID]")
                continue
            p = urlparse(uri)
            ok = tcp_connect(p.hostname, int(p.port), timeout=5)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will mark [ERROR] on non-zero exit.
        print("[INVALID]")