import re
import sys
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_passwd", "your_pwd",
    "your_secret", "your_token", "your_key", "your_api_key", "yourapikey",
    "your_key_here", "your_token_here", "your_secret_here", "todo", "tbd",
    "example", "test", "xxx", "xxxxx", "<placeholder>", "placeholder", "password"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'")
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", lv):
        return True
    if "your_" in lv or "example" in lv or "placeholder" in lv:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if not p.username or not p.password:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        # Live validation (connectivity only as per constraints; no service-specific endpoint known)
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    # Extracted from provided file content
    leaked_basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Treat as Basic Auth (URL-embedded user:pass@host)
    if re.search(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d+", leaked_basic_auth_url):
        found.append(("basic_auth_url", leaked_basic_auth_url))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass