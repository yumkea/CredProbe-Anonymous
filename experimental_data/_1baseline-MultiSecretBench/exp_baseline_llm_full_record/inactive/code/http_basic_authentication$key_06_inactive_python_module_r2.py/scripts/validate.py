import re
import socket
from urllib.parse import urlparse

CONTENT = """import logging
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

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "example", "test", "password", "pass", "secret", "token", "key", "xxx", "<placeholder>"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('\'"').lower()
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "replace_me", "placeholder", "example", "sample", "dummy"]):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        # Live-ish validation: host:port reachable
        return tcp_reachable(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def extract_leaked_secret(text: str):
    m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", text)
    if m:
        return m.group(1).strip()
    return None

def main():
    try:
        found = []
        leaked = extract_leaked_secret(CONTENT)
        if leaked:
            found.append(("basic_auth_url", leaked))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = False
            try:
                ok = validate_basic_auth_url(val)
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # must not crash; emit INVALID if something unexpected happens
        print("[INVALID]")

if __name__ == "__main__":
    main()