import base64
import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "http://testuser:TestPass124!@219.223.206.186:11451"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd",
        "example", "sample", "placeholder", "<placeholder>", "xxxx", "xxx",
        "test", "testuser", "testpass"
    ]
    return any(p in v for p in placeholders) or v in ("", "null", "none")

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname:
        return False
    if p.username is None or p.password is None:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    host = p.hostname
    port = p.port
    if port is None:
        port = 443 if p.scheme == "https" else 80
    if not (1 <= int(port) <= 65535):
        return False
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found_any = False
    try:
        # Detect URL-embedded basic auth
        if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s]+:[^@\s]+@[^/\s]+', LEAKED_SECRET.strip()):
            found_any = True
            ok = validate_basic_auth_url(LEAKED_SECRET)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")
        return

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()