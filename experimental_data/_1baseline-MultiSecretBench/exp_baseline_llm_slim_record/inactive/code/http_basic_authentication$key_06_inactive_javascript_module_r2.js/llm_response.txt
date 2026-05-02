import re
import sys
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "password", "pass", "passwd", "pwd", "token",
        "<placeholder>", "placeholder", "example", "test", "todo", "tbd", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if "example" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.port is None:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 6:
            return "[INVALID]"
        # Live validation: only TCP reachability to host:port (safe, no auth attempt)
        if tcp_check(p.hostname, p.port, timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect URL-embedded basic auth
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s:@]+:[^/\s@]+@', leaked_secret):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in findings:
        sys.stdout.write(validate_basic_auth_url(val) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected runtime problems
        sys.stdout.write("[INVALID]\n")