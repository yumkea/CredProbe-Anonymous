import re
import sys
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "yourpassword", "your_password", "yourpass", "your_pass",
    "yourkey", "your_key", "your_key_here", "yourapikey", "your_api_key",
    "your_api_key_here", "replace_me", "replace-me", "todo", "tbd", "example",
    "sample", "test", "password", "pass", "secret", "token", "apikey", "api_key",
    "xxx", "xxxx", "<placeholder>", "placeholder"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{3,}", v or ""):
        return True
    if "your_" in v and ("key" in v or "pass" in v or "secret" in v or "token" in v):
        return True
    return False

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
        if len(p.password) < 8:
            return False
        # Basic sanity for unusual characters allowed in password; urlparse handles many cases.
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=http://testuser:TestPass123!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$
"""
        found = []

        # Detect URL-embedded basic auth: scheme://user:pass@host[:port][/...]
        url_pattern = re.compile(r'\bhttps?://[^\s/@:]+:[^\s/@]+@[^\s/]+(?:/[^\s]*)?\b')
        for m in url_pattern.finditer(content):
            found.append(("basic_auth_url", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "basic_auth_url":
                    ok = validate_basic_auth_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()