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
http://testuser:TestPass124!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_api_key", "your_key",
    "your_key_here", "todo", "tbd", "example", "test", "xxx", "<placeholder>", "placeholder"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    # Format check + live TCP connect to host:port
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
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        return tcp_reachable(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def validate_basic_auth_header(b64_value: str) -> bool:
    try:
        raw = base64.b64decode(b64_value.strip(), validate=True)
        s = raw.decode("utf-8", errors="strict")
        if ":" not in s:
            return False
        user, pw = s.split(":", 1)
        if not user or not pw:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False
        return True
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    # Conservative URL detection for user:pass@host:port
    pat = re.compile(r'\bhttps?://[^\s/@:]+:[^\s/@]+@(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9\.\-]+)(?::\d{1,5})?(?:/[^\s]*)?\b')
    return list(dict.fromkeys(pat.findall(text)))

def find_basic_auth_headers(text: str):
    # Authorization: Basic <base64>
    pat = re.compile(r'Authorization\s*:\s*Basic\s+([A-Za-z0-9+/=]{8,})', re.IGNORECASE)
    return list(dict.fromkeys(pat.findall(text)))

def main():
    results = []
    try:
        urls = find_basic_auth_urls(FILE_TEXT)
        for u in urls:
            ok = validate_basic_auth_url(u)
            results.append("[VALID]" if ok else "[INVALID]")

        headers = find_basic_auth_headers(FILE_TEXT)
        for h in headers:
            ok = validate_basic_auth_header(h)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; prefer safe invalid if something unexpected occurs
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()