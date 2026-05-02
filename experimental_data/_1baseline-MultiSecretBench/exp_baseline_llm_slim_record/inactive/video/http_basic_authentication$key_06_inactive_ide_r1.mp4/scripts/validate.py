import re
import socket
from urllib.parse import urlsplit

LEAKED_SECRET = "http://testuser:TestPass124!@219.223.206.186:11451"

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd", "xxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "pass", "password", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key_here", "your_password", "your_pass", "your_token", "your_api_key"]):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https"):
            return False
        if not parts.hostname or not parts.port:
            return False
        if parts.username is None or parts.password is None:
            return False
        if is_placeholder(parts.username) or is_placeholder(parts.password):
            return False

        host = parts.hostname
        port = parts.port

        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        found = []
        # Detect URL-embedded basic auth
        if re.search(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s:@]+:[^/\s@]+@', LEAKED_SECRET.strip()):
            found.append(("basic_auth_url", LEAKED_SECRET))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_basic_auth_url(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; label errors as invalid
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()