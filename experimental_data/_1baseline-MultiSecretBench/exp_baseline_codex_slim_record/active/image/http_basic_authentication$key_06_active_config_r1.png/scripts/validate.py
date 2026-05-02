import re
import sys
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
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
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
        findings = []

        if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^@\s]+@[^/\s]+', leaked_secret):
            findings.append(("basic_auth_url", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()