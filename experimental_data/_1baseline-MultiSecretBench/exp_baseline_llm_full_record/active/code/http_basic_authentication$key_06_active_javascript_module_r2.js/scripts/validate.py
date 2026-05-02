import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "replace", "placeholder", "<placeholder>",
        "example", "test", "todo", "tbd", "xxx", "dummy", "sample", "default"
    ]
    return any(p in s2 for p in placeholders)

def validate_basic_auth_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if u.username is None or u.password is None:
            return False
        if not u.username or not u.password:
            return False
        if len(u.password) < 6:
            return False
        if is_placeholder(u.username) or is_placeholder(u.password):
            return False
        port = u.port
        if port is None:
            port = 443 if u.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        with socket.create_connection((u.hostname, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect URL-embedded Basic Auth
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s]+:[^@\s]+@[^/\s]+', leaked_secret.strip()):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected top-level errors
        print("[INVALID]")