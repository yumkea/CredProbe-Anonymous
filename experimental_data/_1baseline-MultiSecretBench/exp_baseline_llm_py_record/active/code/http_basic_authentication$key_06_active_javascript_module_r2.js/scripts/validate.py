import re
import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v in ("", "null", "none", "nil"):
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test"
    ]
    if any(p in v for p in placeholders):
        return True
    if re.fullmatch(r"x{3,}", v) is not None:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not p.username or not p.password:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        if not tcp_connect(p.hostname, port, timeout=5.0):
            return False
        return True
    except Exception:
        return False

def main():
    results = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
    # Detect HTTP Basic Auth URL with embedded user:pass@
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s]+@', leaked_secret):
        ok = validate_basic_auth_url(leaked_secret)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")