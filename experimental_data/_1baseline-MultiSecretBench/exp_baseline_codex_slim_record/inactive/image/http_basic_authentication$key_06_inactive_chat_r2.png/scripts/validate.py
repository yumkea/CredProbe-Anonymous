import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "example", "test", "sample", "placeholder"
    }
    return s in placeholders or s.startswith("your_")

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if p.port is None:
            return False
        return True
    except Exception:
        return False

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
        findings = []

        url_pattern = re.compile(r'https?://[^\s\'"<>]+')
        for m in url_pattern.finditer(content):
            u = m.group(0)
            if re.search(r'https?://[^/\s:@]+:[^@\s/]+@', u):
                findings.append(("basic_auth", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, val in findings:
            if ftype == "basic_auth":
                if validate_basic_auth_url(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()