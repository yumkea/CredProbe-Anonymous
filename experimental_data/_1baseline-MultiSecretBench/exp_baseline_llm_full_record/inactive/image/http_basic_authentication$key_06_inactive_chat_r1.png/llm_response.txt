import re
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
    "yourpassword", "your_password_here", "todo", "tbd", "xxx", "example", "test"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{3,}", v or ""):
        return True
    if "placeholder" in v:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if not p.username or not p.password:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        return tcp_reachable(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    # conservative: only http(s)://user:pass@host:port
    pattern = re.compile(r"https?://[^\s/@:]+:[^\s/@]+@[A-Za-z0-9\.\-]+:\d{2,5}")
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    findings = []

    for url in find_basic_auth_urls(text):
        findings.append(("basic_auth_url", url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for a single unknown failure context
        print("[INVALID]")