import re
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "example", "test", "xxx", "<placeholder>", "placeholder"
    ]
    return any(p in v for p in placeholders)

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 6:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []

        leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

        # Detect basic auth in URL form user:pass@host
        if re.search(r'^[a-zA-Z][a-zA-Z0-9+.\-]*://[^/\s:@]+:[^/\s@]+@', leaked_secret.strip()):
            found.append(("basic_auth_url", leaked_secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_basic_auth_url(val)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not raise; print INVALID on any error
        print("[INVALID]")

if __name__ == "__main__":
    main()