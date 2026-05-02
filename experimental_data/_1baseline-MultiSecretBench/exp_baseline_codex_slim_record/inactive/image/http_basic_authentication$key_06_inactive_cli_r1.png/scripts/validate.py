import re
import base64
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined", "sample"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if p.port is not None and not (1 <= p.port <= 65535):
            return False
        raw = f"{p.username}:{p.password}".encode("utf-8")
        b64 = base64.b64encode(raw).decode("ascii")
        if not b64:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=http://testuser:TestPass124!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$"""
        findings = []

        m = re.search(r"LEAKED_SECRET_VALUE=(http[s]?://[^\s]+)", text)
        if m:
            findings.append(("basic_auth_url", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()