import re
import base64
import socket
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

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere", "todo",
    "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test", "dummy", "sample"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    if v.startswith("example") or v.endswith("example"):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        # Live validation: reachability of host:port (service existence check)
        return tcp_connect(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    # Match http(s)://user:pass@host:port with conservative user/pass charset
    pattern = re.compile(r'\bhttps?://[A-Za-z0-9._~-]{1,64}:[^@\s]{1,128}@(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9.-]+):\d{2,5}\b')
    return pattern.findall(text)

def main():
    findings = []

    # Detect URL-embedded Basic Auth
    urls = find_basic_auth_urls(FILE_TEXT)
    for u in urls:
        findings.append(("basic_auth_url", u))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected issue
        print("[INVALID]")