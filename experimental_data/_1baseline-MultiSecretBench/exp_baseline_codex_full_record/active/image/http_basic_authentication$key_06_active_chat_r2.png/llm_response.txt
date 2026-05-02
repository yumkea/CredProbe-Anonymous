import re
import base64
from urllib.parse import urlparse

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        # RFC basic-auth token format check via base64 encode/decode round-trip
        token = f"{p.username}:{p.password}".encode("utf-8")
        b64 = base64.b64encode(token)
        dec = base64.b64decode(b64)
        if dec != token:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []
    content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass123!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    urls = re.findall(r'https?://[^\s]+', content)
    for u in urls:
        parsed = urlparse(u)
        if parsed.username is not None and parsed.password is not None:
            findings.append(("basic_auth_url", u))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        if typ == "basic_auth_url":
            print("[VALID]" if validate_basic_auth_url(val) else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")