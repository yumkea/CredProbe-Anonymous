import re
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "sample",
        "<placeholder>", "placeholder", "test_token", "test_key", "dummy"
    ]
    return any(p in v for p in placeholders)

def validate_basic_auth_url(url: str) -> str:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return "[INVALID]"
        if not u.hostname or not u.port:
            return "[INVALID]"
        if u.username is None or u.password is None:
            return "[INVALID]"
        if is_placeholder(u.username) or is_placeholder(u.password):
            return "[INVALID]"
        if len(u.password) < 8:
            return "[INVALID]"
        reachable = tcp_check(u.hostname, int(u.port), timeout=5.0)
        return "[VALID]" if reachable else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'HTTP Basic Auth URL'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'http://testuser:TestPass123!@219.223.206.186:11451'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""
        findings = []

        m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", content)
        if m:
            findings.append(("basic_auth_url", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "basic_auth_url":
                print(validate_basic_auth_url(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()