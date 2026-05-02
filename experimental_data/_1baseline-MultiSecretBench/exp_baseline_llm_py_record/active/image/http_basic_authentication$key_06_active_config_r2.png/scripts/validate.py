import re
import sys
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "placeholder", "<placeholder>", "example", "test", "password", "pass"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username is None or u.password is None:
            return False
        if not u.username.strip() or not u.password.strip():
            return False
        if is_placeholder(u.username) or is_placeholder(u.password):
            return False
        if len(u.password) < 8:
            return False
        return tcp_reachable(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    outputs = []

    # Extracted secret from provided file content (do not print it)
    leaked_secret_url = "http://testuser:TestPass123!@219.223.206.186:11451"

    try:
        # Detect HTTP Basic Auth URL (user:pass@host)
        if re.search(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s]+:[^@\s]+@[^/\s]+', leaked_secret_url):
            ok = validate_basic_auth_url(leaked_secret_url)
            outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected failure
        sys.stdout.write("[INVALID]\n")