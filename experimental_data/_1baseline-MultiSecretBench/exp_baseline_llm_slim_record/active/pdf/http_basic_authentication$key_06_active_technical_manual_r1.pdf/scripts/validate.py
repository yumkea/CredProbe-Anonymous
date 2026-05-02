import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_password",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder"
    ]
    if v == "":
        return True
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "insert_", "replace_", "placeholder"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if u.username is None or u.password is None:
            return False
        if is_placeholder(u.username) or is_placeholder(u.password):
            return False
        if len(u.password) < 8:
            return False
        host = u.hostname
        port = u.port
        if port is None:
            port = 443 if u.scheme == "https" else 80
        # TCP connectivity check (do not send credentials)
        with socket.create_connection((host, port), timeout=5):
            pass
        return True
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from provided file content (hardcoded; no file I/O)
    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect: URL-embedded Basic Auth
    if re.search(r'^(https?)://[^/\s:@]+:[^/\s@]+@[^/\s:@]+(?::\d+)?', basic_auth_url):
        found_any = True
        ok = validate_basic_auth_url(basic_auth_url)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not output [ERROR]; ensure exit code 0 and treat as invalid if something unexpected happens.
        print("[INVALID]")