import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not port:
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        if not url or is_placeholder(url):
            return "[INVALID]"
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        user = p.username
        pw = p.password
        if not user or not pw:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pw):
            return "[INVALID]"
        if len(pw) < 8:
            return "[INVALID]"
        # Live validation: at minimum ensure host:port reachable (no credential verification endpoint specified).
        return "[VALID]" if tcp_check(p.hostname, p.port, timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    results = []
    # Detect URL-embedded basic auth
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^/\s@]+@[^/\s]+', leaked_secret.strip()):
        results.append(validate_basic_auth_url(leaked_secret))

    if not results:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for r in results:
        sys.stdout.write(r + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for any unexpected failure
        sys.stdout.write("[INVALID]\n")