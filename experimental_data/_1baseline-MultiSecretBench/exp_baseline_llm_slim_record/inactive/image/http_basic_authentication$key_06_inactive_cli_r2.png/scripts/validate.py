import re
import sys
from urllib.parse import urlsplit

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "<placeholder>", "password", "pass", "test"
    ]
    return v in placeholders or v.startswith("your_") or v.startswith("example")

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlsplit(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        user = p.username
        pwd = p.password
        if not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(user) < 2 or len(pwd) < 8:
            return False
        if any(ch.isspace() for ch in user + pwd):
            return False
        return True
    except Exception:
        return False

def detect_and_validate(text: str):
    results = []

    # HTTP Basic Auth URL (user:pass@host)
    url_pat = re.compile(r'\bhttps?://[^\s\'"]+')
    for m in url_pat.finditer(text):
        url = m.group(0).rstrip(").,;")
        try:
            p = urlsplit(url)
            if p.username is not None and p.password is not None and p.hostname:
                results.append("[VALID]" if validate_basic_auth_url(url) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    return results

def main():
    content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=http://testuser:TestPass124!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$
"""
    try:
        results = detect_and_validate(content)
        if results:
            for r in results:
                sys.stdout.write(r + "\n")
        else:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()