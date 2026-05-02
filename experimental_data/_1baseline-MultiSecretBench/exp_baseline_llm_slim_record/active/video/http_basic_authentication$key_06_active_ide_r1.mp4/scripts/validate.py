import re
import socket
from urllib.parse import urlparse, unquote

FILE_CONTENT = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'HTTP Basic Auth URL'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'http://testuser:TestPass123!@219.223.206.186:11451'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-S
"""

TIMEOUT = 5.0


def extract_basic_auth_urls(text):
    # Conservative: only http/https URLs with user:pass@host[:port]
    pattern = re.compile(
        r"""(?P<url>https?://(?P<user>[^/\s:@]+):(?P<pw>[^/\s@]+)@(?P<host>[^/\s:]+)(?::(?P<port>\d{1,5}))?)""",
        re.IGNORECASE,
    )
    results = []
    for m in pattern.finditer(text):
        results.append(m.group("url"))
    return results


def is_placeholder(s):
    s_l = s.strip().lower()
    bad = {
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "yourtokenhere",
        "your_token_here",
        "todo",
        "tbd",
        "example",
        "test",
        "password",
        "pass",
        "secret",
        "<placeholder>",
        "xxxx",
        "xxx",
        "null",
        "none",
    }
    if s_l in bad:
        return True
    if re.fullmatch(r"x{3,}", s_l):
        return True
    if "placeholder" in s_l:
        return True
    return False


def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        # urlparse will set username/password if in netloc
        user = p.username
        pw = p.password
        if user is None or pw is None:
            return False
        user = unquote(user)
        pw = unquote(pw)
        if not user or not pw:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False
        if len(pw) < 6:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False

        # Live validation: TCP connect to host:port
        # If reachable -> VALID, else INVALID
        try:
            with socket.create_connection((p.hostname, int(port)), timeout=TIMEOUT):
                return True
        except Exception:
            return False
    except Exception:
        return False


def main():
    try:
        findings = []

        # Basic Auth URL
        for url in extract_basic_auth_urls(FILE_CONTENT):
            findings.append(("basic_auth_url", url))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "basic_auth_url":
                    ok = validate_basic_auth_url(value)
                else:
                    ok = False
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must exit 0; do not print [ERROR]
        print("[INVALID]")


if __name__ == "__main__":
    main()