import re
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "none", "null", "undefined"
    }
    return v in placeholders or "your_" in v or "example" in v

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = """import logging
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
        url_matches = re.findall(r"https?://[^\s'\"<>]+", content)
        for u in url_matches:
            if "@" in u and "://" in u:
                results.append("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()