import re
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "example", "test", "xxx", "xxxxx", "<placeholder>", "placeholder",
    "password", "pass", "token", "secret", "apikey", "api_key", "key"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    if "your_" in low and ("key" in low or "token" in low or "password" in low or "secret" in low):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False

        # Basic sanity on credentials
        if len(p.username) < 1 or len(p.password) < 4:
            return False

        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        # Live validation: TCP connectivity check to host:port
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
    found = []

    # Detect URL-embedded basic auth
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.\-]*://[^/\s:@]+:[^/\s@]+@', leaked_secret.strip()):
        found.append(("basic_auth_url", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")