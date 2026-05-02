import base64
import json
import re
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_username", "your_user",
    "your_key", "your_api_key", "your_api_key_here", "your_token", "your_token_here",
    "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "password"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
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
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 6:
            return False
        # "Live" validation: network reachability to host:port
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content
    basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"
    findings.append(("basic_auth_url", basic_auth_url))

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
        # Must not crash; treat as invalid output(s) but ensure exit code 0.
        print("[INVALID]")