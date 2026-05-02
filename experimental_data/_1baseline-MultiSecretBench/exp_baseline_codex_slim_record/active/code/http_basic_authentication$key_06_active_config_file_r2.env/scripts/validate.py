import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", ""
    }
    return s in placeholders

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
        findings = []

        if re.match(r"^https?://[^/\s:@]+:[^/\s:@]+@[^/\s]+", leaked_secret):
            findings.append(("basic_auth_url", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")