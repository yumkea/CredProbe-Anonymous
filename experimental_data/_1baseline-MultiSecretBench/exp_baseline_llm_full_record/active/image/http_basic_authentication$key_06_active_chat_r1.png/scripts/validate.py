import re, sys, socket, base64
from urllib.parse import urlparse

TEXT = """Mina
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
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "example", "test", "xxx", "<placeholder>", "placeholder", "dummy", "sample"
}

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    if not s:
        return True
    if s in PLACEHOLDERS:
        return True
    if any(p in s for p in ["your_", "replace", "placeholder", "example", "changeme", "todo"]):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        pu = urlparse(url)
        if pu.scheme not in ("http", "https"):
            return "[INVALID]"
        if not pu.hostname or not pu.port:
            return "[INVALID]"
        user = pu.username
        pw = pu.password
        if not user or not pw:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pw):
            return "[INVALID]"
        if len(pw) < 8:
            return "[INVALID]"
        # Basic auth format is usable if it can be encoded + host:port reachable
        token = f"{user}:{pw}".encode("utf-8")
        base64.b64encode(token).decode("ascii")
        if tcp_reachable(pu.hostname, int(pu.port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def find_basic_auth_urls(text: str):
    # Conservative: only match explicit scheme://user:pass@host:port
    pat = re.compile(r'\bhttps?://[^\s/@:]+:[^\s/@]+@(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9\.\-]+):\d{2,5}\b')
    return pat.findall(text)

def main():
    results = []
    try:
        urls = find_basic_auth_urls(TEXT)
        for u in urls:
            results.append(validate_basic_auth_url(u))
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; if anything unexpected, under-report safely
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()