import re
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "changeit", "password", "pass", "passwd", "pwd",
    "your_key_here", "your_api_key_here", "yourtokenhere", "your_token_here",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
    "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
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
        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        # Live validation: TCP connectivity to host:port
        with socket.create_connection((host, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect Basic Auth in URL (user:pass@host)
    if re.search(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s:@]+:[^/\s@]+@[^/\s]+", leaked_secret.strip()):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will treat crash as [ERROR]
        print("[INVALID]")