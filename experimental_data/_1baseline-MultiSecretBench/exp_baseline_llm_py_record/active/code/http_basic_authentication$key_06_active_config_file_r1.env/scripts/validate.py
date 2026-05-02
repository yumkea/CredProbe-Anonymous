import re
import sys
import base64
import socket
from urllib.parse import urlparse

CONTENT = r'''APP_NAME=shadowforge
SECRET_TYPE="HTTP Basic Auth URL"
SECRET_STATUS="active"
LEAKED_SECRET="http://testuser:TestPass123!@219.223.206.186:11451"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
'''

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_password",
    "password", "passwd", "pwd", "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>"
}

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{4,}", t):
        return True
    if "your_" in t or "your-" in t:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url.strip().strip('"').strip("'"))
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        host = p.hostname
        with socket.create_connection((host, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    try:
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*("([^"]+)"|\'([^\']+)\'|([^\s#]+))', CONTENT)
        if m:
            leaked = m.group(2) or m.group(3) or m.group(4)
            if leaked and re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', leaked):
                p = urlparse(leaked)
                if p.username is not None and p.password is not None:
                    findings.append(("basic_auth_url", leaked))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()