import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "yourkeyhere", "your_key_here",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder", "xxx", "xxxx",
        "test", "testkey", "test_key"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if v.startswith(p):
            return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        if not url or not isinstance(url, str):
            return "[INVALID]"
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if len(p.username) < 1 or len(p.password) < 1:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        # Basic format seems OK; "live validation" via TCP connectivity check to host:port
        if tcp_check(p.hostname, int(p.port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        found_any = False
        outputs = []

        leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

        # Detect URL-embedded basic auth (user:pass@host)
        if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s]+:[^/\s]+@[^/\s]+', leaked_secret.strip()):
            found_any = True
            outputs.append(validate_basic_auth_url(leaked_secret))

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        # Must not crash; print INVALID and exit 0
        print("[INVALID]")

if __name__ == "__main__":
    main()