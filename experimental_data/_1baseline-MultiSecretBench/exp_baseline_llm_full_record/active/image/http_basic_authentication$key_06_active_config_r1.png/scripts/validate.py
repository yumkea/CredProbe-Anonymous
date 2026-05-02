import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "your_token_here", "yourpassword", "your_password", "example", "test", "todo",
    "xxx", "xxxxx", "<placeholder>", "placeholder", "put_your", "replace_me"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        user = p.username
        pwd = p.password
        if not user or not pwd:
            return False
        if len(user) < 1 or len(pwd) < 4:
            return False
        # TCP connectivity check only (no credential disclosure to remote service).
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(timeout)
            s.connect((p.hostname, int(p.port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect HTTP Basic Auth in URL (user:pass@host)
    if re.search(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s:@]+:[^/\s@]+@[^/\s]+", leaked_secret.strip()):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value, timeout=5.0)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)