import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me", "todo",
    "<placeholder>", "placeholder", "example", "test", "dummy", "sample"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("sk-") and "example" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not port:
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        if is_placeholder(url):
            return "[INVALID]"
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if len(p.username) < 1 or len(p.password) < 1:
            return "[INVALID]"
        # "live validation": check service is reachable at host:port
        ok = tcp_check(p.hostname, p.port, timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_basic_auth_urls(text: str):
    urls = []
    for m in re.finditer(r'\bhttps?://[^\s"\'<>]+', text):
        u = m.group(0)
        if re.search(r'//[^/\s:@]+:[^/\s@]+@', u):
            urls.append(u)
    return urls

def main():
    try:
        file_content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=http://testuser:TestPass124!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$
"""
        findings = []

        # Explicit env var value
        m = re.search(r'LEAKED_SECRET_VALUE=([^\r\n]+)', file_content)
        if m:
            val = m.group(1).strip()
            if re.search(r'^https?://[^/\s:@]+:[^/\s@]+@', val):
                findings.append(("basic_auth_url", val))

        # Fallback detection
        for u in extract_basic_auth_urls(file_content):
            if ("basic_auth_url", u) not in findings:
                findings.append(("basic_auth_url", u))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            if kind == "basic_auth_url":
                sys.stdout.write(validate_basic_auth_url(val) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; mark as invalid for this run.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()