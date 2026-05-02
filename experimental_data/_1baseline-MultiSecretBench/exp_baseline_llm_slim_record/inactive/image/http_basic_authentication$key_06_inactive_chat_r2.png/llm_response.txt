import re, sys
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_passwd", "your_pwd",
    "your_key", "your_api_key", "your_api_key_here", "your_token", "your_secret",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "password", "pass", "secret", "token", "apikey"
}

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    if not s:
        return True
    if s in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    if "your_" in s or "placeholder" in s:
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
        if len(p.username) < 1 or len(p.password) < 8:
            return False
        if p.port is None:
            return False
        if not (1 <= int(p.port) <= 65535):
            return False
        return True
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    urls = []
    for m in re.finditer(r"\bhttps?://[^\s<>()]+", text):
        u = m.group(0).rstrip(".,;)'\"")
        if "@" in u and "://" in u:
            urls.append(u)
    return urls

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found_any = False

        # Detect Basic Auth URL
        basic_urls = find_basic_auth_urls(content)
        for u in basic_urls:
            # Validate format only (no network per requirements for basic auth URL)
            found_any = True
            if validate_basic_auth_url(u):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID on error and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)