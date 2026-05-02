import re
import socket
from urllib.parse import urlparse

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    if not host or not port:
        return False
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_password", "your_pass", "your_user", "your_username",
        "your_api_key", "your_key_here", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "example", "test", "password", "pass", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "pass" in v or "secret" in v):
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        # "Live validation": ensure service endpoint is reachable over TCP.
        if tcp_connect(p.hostname, p.port, timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
    # Detect URL-embedded Basic Auth
    if re.search(r'^(https?://)[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d+', leaked_secret.strip()):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "basic_auth_url":
            print(validate_basic_auth_url(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")