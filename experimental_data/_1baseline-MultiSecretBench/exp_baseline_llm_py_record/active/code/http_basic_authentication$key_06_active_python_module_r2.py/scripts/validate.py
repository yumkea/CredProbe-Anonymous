import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_token_here", "todo", "tbd", "example", "test", "<placeholder>", "xxxx", "xxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    if not isinstance(url, str) or not url:
        return False
    if is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if not p.username or p.password is None:
            return False
        # Basic sanity checks
        if len(p.username) < 1 or len(p.password) < 6:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        # "Live validation": host:port reachable
        return tcp_connect(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    found_any = False
    results = []

    # Embedded detected secret from file content (do not print it)
    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    found_any = True
    try:
        ok = validate_basic_auth_url(leaked_secret)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID instead of crashing
        print("[INVALID]")