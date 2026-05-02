import socket
import re
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = {
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "yourpassword", "your_password", "password", "pass", "secret", "token",
        "example", "test", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder"
    }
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
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        # Live-ish validation: TCP connectivity to the target host:port
        return tcp_check(p.hostname, p.port, timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content (hardcoded, no file I/O)
    basic_auth_urls = [
        "http://testuser:TestPass123!@219.223.206.186:11451",
    ]

    for u in basic_auth_urls:
        findings.append(("basic_auth_url", u))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")