import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd",
        "xxx", "xxxx", "example", "sample", "test", "password", "pass", "secret",
        "<placeholder>", "placeholder", "replace_me", "replace-me", "insert", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v or "your " in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_basic_auth_url(u: str) -> bool:
    try:
        p = urlparse(u)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if p.username.strip() == "" or p.password.strip() == "":
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        return True
    except Exception:
        return False

def validate_ip_port_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []

    url = "http://testuser:TestPass124!@219.223.206.186:11451"
    if validate_basic_auth_url(url):
        findings.append(("basic_auth_url_format", True))
        try:
            p = urlparse(url)
            reachable = validate_ip_port_reachable(p.hostname, p.port or (443 if p.scheme == "https" else 80), timeout=5.0)
            findings.append(("host_port_connectivity", reachable))
        except Exception:
            findings.append(("host_port_connectivity", False))
    else:
        findings.append(("basic_auth_url_format", False))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, ok in findings:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)