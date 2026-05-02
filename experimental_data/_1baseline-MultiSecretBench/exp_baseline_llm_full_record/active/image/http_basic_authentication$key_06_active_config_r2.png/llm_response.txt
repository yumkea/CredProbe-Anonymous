import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "xxxx", "example", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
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
        if len(p.password) < 4:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        # Basic format checks passed; now do a live connectivity check to host:port
        # (No request path available; TCP connect validates reachability)
        s = socket.create_connection((p.hostname, int(port)), timeout=5)
        try:
            s.settimeout(5)
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect URL-embedded basic auth (user:pass@host)
    if re.search(r"://[^/\s]+:[^/\s]+@", leaked_secret):
        ok = validate_basic_auth_url(leaked_secret)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")