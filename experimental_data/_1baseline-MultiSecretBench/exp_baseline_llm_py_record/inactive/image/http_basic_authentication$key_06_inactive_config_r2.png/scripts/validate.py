import re
import sys
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your token", "yourtoken", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "placeholder", "xxx", "xxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and "key" in v:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        # live validation: TCP connect to host:port
        with socket.create_connection((p.hostname, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    try:
        leaked = "http://testuser:TestPass124!@219.223.206.186:11451"

        findings = []

        # Detect URL-embedded basic auth
        if re.search(r'^(https?://)[^/\s:@]+:[^/\s@]+@[^/\s]+', leaked.strip(), re.IGNORECASE):
            findings.append(("basic_auth_url", leaked))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "basic_auth_url":
                    ok = validate_basic_auth_url(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not raise; if something unexpected happens, mark as INVALID for one finding if any,
        # otherwise NOT_FOUND.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()