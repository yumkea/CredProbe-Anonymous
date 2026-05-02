import re
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "dummy", "sample"
    }
    return s in placeholders or s == "" or s.startswith("your_")

def validate_basic_auth_url(url):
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
        return True
    except Exception:
        return False

def main():
    results = []
    text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=http://testuser:TestPass124!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$"""

    m = re.search(r'LEAKED_SECRET_VALUE=(http[s]?://[^\s]+)', text)
    if m:
        url = m.group(1).strip()
        if validate_basic_auth_url(url):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")