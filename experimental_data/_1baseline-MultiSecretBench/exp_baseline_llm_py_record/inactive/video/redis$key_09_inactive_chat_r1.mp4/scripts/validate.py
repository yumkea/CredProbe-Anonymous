import socket
import sys
from urllib.parse import urlparse

def validate_redis_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host or port <= 0 or port > 65535:
            return False
        # TCP reachability check only (allowed)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    # Extracted from provided file content (hardcoded; no file I/O).
    candidates = [
        "redis://:TestPass124!@219.223.206.186:6380/0",
        "redis://TestPass124!@219.223.206.186:6380/0",
    ]

    found_any = False
    printed = set()

    for uri in candidates:
        if uri in printed:
            continue
        printed.add(uri)
        found_any = True
        try:
            ok = validate_redis_uri(uri, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)