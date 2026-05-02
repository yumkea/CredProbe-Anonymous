import re
import sys
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "yourtokenhere", "your_token_here", "todo", "tbd", "example", "sample", "test",
    "<placeholder>", "placeholder", "xxx", "xxxx", "password", "pass", "secret", "token", "key"
}

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().lower()
    if not t:
        return True
    t2 = re.sub(r'[\s\-_]+', '', t)
    if t in PLACEHOLDERS or t2 in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*]{3,}", t):
        return True
    if "your" in t and ("key" in t or "token" in t or "secret" in t or "password" in t):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if u.username is None or u.password is None:
            return False
        user = u.username
        pwd = u.password
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(user) < 1 or len(pwd) < 1:
            return False
        if len(pwd) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

        # Detect Basic Auth in URL (user:pass@host)
        if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^/\s@]+@', leaked_secret):
            findings.append(("basic_auth_url", leaked_secret))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            try:
                if kind == "basic_auth_url":
                    ok = validate_basic_auth_url(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not raise; always exit 0 and do not print [ERROR]
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()