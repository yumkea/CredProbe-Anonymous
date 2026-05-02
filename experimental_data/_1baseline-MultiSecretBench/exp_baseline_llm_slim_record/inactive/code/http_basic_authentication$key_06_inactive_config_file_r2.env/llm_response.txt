import re
import sys
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "todo", "tbd", "example", "test", "xxx", "placeholder", "<placeholder>", "none", "null"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{4,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 4:
            return False
        # basic connectivity check to host:port (no creds leaked, no HTTP request required)
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        with socket.create_connection((p.hostname, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect HTTP Basic Auth URL (user:pass@host)
    if re.search(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s]+:[^@\s]+@[^/\s]+", leaked_secret.strip()):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID on any unexpected error
        sys.stdout.write("[INVALID]\n")