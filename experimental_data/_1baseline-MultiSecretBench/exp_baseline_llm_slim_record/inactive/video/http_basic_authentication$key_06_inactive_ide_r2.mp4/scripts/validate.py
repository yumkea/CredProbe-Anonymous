import base64
import re
import socket
import sys
from urllib.parse import urlparse

FILE_TEXT = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'HTTP Basic Auth URL'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'http://testuser:TestPass124!@219.223.206.186:11451'
"""

def safe_print(label: str) -> None:
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "replace", "placeholder", "example", "test", "todo",
        "xxxx", "xxx", "<", ">", "dummy"
    ]
    return any(p in v for p in placeholders)

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if port <= 0 or port > 65535:
            return "[INVALID]"
        # Live-ish validation: verify endpoint reachability (TCP connect). Auth validation not possible generically.
        if tcp_check(p.hostname, port, timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def find_basic_auth_urls(text: str):
    # Conservative: only detect scheme://user:pass@host[:port] forms without spaces.
    candidates = set()
    for m in re.finditer(r'\bhttps?://[^\s\'"]+@[^\s\'"]+', text):
        candidates.add(m.group(0))
    # Also parse common quoted URL values
    return sorted(candidates)

def main():
    try:
        findings = []

        # Specific leaked secret present in file
        leaked = "http://testuser:TestPass124!@219.223.206.186:11451"
        if leaked in FILE_TEXT:
            findings.append(("basic_auth_url", leaked))

        # Generic scan for basic auth in URLs (avoid overreporting)
        for u in find_basic_auth_urls(FILE_TEXT):
            if u != leaked:
                # Only accept if it parses cleanly as having user/pass
                try:
                    p = urlparse(u)
                    if p.username is not None and p.password is not None and p.hostname:
                        findings.append(("basic_auth_url", u))
                except Exception:
                    pass

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "basic_auth_url":
                safe_print(validate_basic_auth_url(value))
            else:
                safe_print("[INVALID]")
    except Exception:
        # Must not raise; print INVALID for any unhandled issue
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()