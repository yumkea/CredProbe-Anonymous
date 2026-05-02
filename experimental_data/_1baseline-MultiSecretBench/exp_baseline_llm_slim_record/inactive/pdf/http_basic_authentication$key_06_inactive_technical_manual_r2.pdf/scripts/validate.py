import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
        "your_token_here", "todo", "tbd", "<placeholder>", "placeholder", "example",
        "sample", "test", "xxxx", "xxx", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{4,}", v):
        return True
    return False

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 4:
            return False
        # Live validation: TCP connectivity to host:port
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    # Embedded detected credential from provided file content
    basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect and validate only if it matches expected URL-embedded basic auth form
    if re.search(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d{2,5}", basic_auth_url.strip()):
        found.append(("basic_auth_url", basic_auth_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, value in found:
        try:
            ok = validate_basic_auth_url(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; print INVALID for any unexpected runtime issue
        print("[INVALID]")