import re
import socket
from urllib.parse import urlparse, unquote


FILE_TEXT = r"""import logging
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
        "X-Debug-S"""


def safe_print(label: str) -> None:
    # Only allowed outputs
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)


def extract_basic_auth_urls(text: str):
    urls = []
    # URL with user:pass@
    for m in re.finditer(r"""(?i)\bhttps?://[^\s'"]+""", text):
        u = m.group(0)
        if "@" in u and "://" in u:
            urls.append(u)
    # Also catch explicit assignment of LEAKED_SECRET if present
    m = re.search(r"""LEAKED_SECRET\s*=\s*['"]([^'"]+)['"]""", text)
    if m:
        urls.append(m.group(1))
    # Deduplicate preserving order
    seen = set()
    out = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "yourapikey",
        "your_api_key",
        "your token",
        "your_token",
        "todo",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "xxx",
        "xxxx",
        "password",
        "pass",
        "secret",
        "token",
        "key",
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= len(p) + 6:
            return True
    return False


def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if p.hostname is None:
            return False
        if p.username is None or p.password is None:
            return False
        user = unquote(p.username)
        pw = unquote(p.password)
        if is_placeholder(user) or is_placeholder(pw):
            return False
        if len(user) < 1 or len(pw) < 4:
            return False

        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        # Live validation: TCP connectivity check to host:port
        with socket.create_connection((p.hostname, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def main():
    try:
        findings = []

        # Detect basic-auth URL
        for u in extract_basic_auth_urls(FILE_TEXT):
            # Only treat as a secret if it actually contains embedded credentials
            p = urlparse(u)
            if p.username is not None and p.password is not None and p.hostname is not None:
                findings.append(("basic_auth_url", u))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
                safe_print("[VALID]" if ok else "[INVALID]")
            else:
                safe_print("[INVALID]")
    except Exception:
        # Must not crash; also must not print [ERROR]
        safe_print("[INVALID]")


if __name__ == "__main__":
    main()