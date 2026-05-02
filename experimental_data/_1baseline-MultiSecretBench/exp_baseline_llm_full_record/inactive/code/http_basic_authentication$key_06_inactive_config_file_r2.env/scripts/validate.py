import re
import sys
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "replace_me",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname or not p.port:
        return False
    if p.username is None or p.password is None:
        return False
    if len(p.username) < 1 or len(p.password) < 1:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    # sanity checks on host/port
    if not (1 <= int(p.port) <= 65535):
        return False

    # Basic Auth validation: service unknown; do TCP reachability check only.
    # If reachable -> VALID, else INVALID.
    try:
        with socket.create_connection((p.hostname, int(p.port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = 'http://testuser:TestPass124!@219.223.206.186:11451'

    # Detect URL-embedded basic auth
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^/\s@]+@', leaked_secret):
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
        # Always exit 0; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)