import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        if p.port is not None and not (1 <= p.port <= 65535):
            return "[INVALID]"
        host = p.hostname
        port = p.port if p.port is not None else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            res = s.connect_ex((host, port))
        finally:
            s.close()
        if res == 0:
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        file_content = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'HTTP Basic Auth URL'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'http://testuser:TestPass124!@219.223.206.186:11451'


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
        found = []

        m = re.search(r"LEAKED_SECRET\s*=\s*['\"]([^'\"]+)['\"]", file_content)
        if m:
            candidate = m.group(1).strip()
            if re.match(r"^https?://[^/\s:@]+:[^@\s]+@[^/\s:]+(?::\d{1,5})?(?:/.*)?$", candidate):
                found.append(candidate)

        if not found:
            print("[NOT_FOUND]")
            return

        for item in found:
            print(validate_basic_auth_url(item))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()