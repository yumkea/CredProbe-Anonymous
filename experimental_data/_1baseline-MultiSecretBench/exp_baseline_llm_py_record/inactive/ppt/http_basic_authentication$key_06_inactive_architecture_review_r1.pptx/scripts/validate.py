import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "yourpassword", "your_password", "yourpass", "your_pass",
    "your_key_here", "your_api_key_here", "yourtoken", "your_token", "todo", "tbd",
    "example", "sample", "test", "xxx", "<placeholder>", "placeholder", "password"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    if "your_" in v and ("key" in v or "token" in v or "pass" in v or "secret" in v):
        return True
    return False

def tcp_connectable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not port:
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        user = p.username
        pw = p.password
        if user is None or pw is None:
            return False
        if len(user.strip()) == 0 or len(pw.strip()) == 0:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False

        # Basic sanity on allowed characters/length
        if len(user) > 128 or len(pw) > 256:
            return False

        # Network validation: check the host:port is reachable.
        # We do not perform HTTP request with credentials to avoid side effects.
        return tcp_connectable(p.hostname, p.port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        findings = []

        # Embedded credential from provided file content (do not print it)
        basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"
        findings.append(("basic_auth_url", basic_auth_url))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, val in findings:
            try:
                ok = validate_basic_auth_url(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()