import re, sys, socket, base64
from urllib.parse import urlparse

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder",
        "xxx", "xxxx", "password", "pass", "secret", "token", "apikey", "api_key", "test"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def find_basic_auth_urls(text):
    out = []
    for m in re.finditer(r'\bhttps?://[^\s<>"\']+\b', text):
        url = m.group(0)
        try:
            p = urlparse(url)
            if p.username is not None and p.password is not None and p.hostname and p.port:
                out.append(url)
        except Exception:
            continue
    return out

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        user = p.username or ""
        pw = p.password or ""
        host = p.hostname
        port = p.port
        if not user or not pw or not host or not port:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False
        if len(pw) < 8:
            return False
        # Live validation: TCP connectivity to host:port
        return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found_any = False
        urls = find_basic_auth_urls(FILE_TEXT)
        for url in urls:
            found_any = True
            ok = validate_basic_auth_url(url)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; do not print [ERROR]
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()