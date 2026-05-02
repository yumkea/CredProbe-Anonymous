import re
import sys
import base64
import socket
from urllib.parse import urlparse

FILE_TEXT = """Architecture Review
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass124!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
    "insert", "replace", "dummy", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "replace_me", "changeme", "todo", "example", "placeholder", "<", ">"]):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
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
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        user = p.username
        pw = p.password
        if len(user) < 1 or len(pw) < 1:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False
        # Basic sanity: ensure we can build basic auth header value
        token = base64.b64encode((user + ":" + pw).encode("utf-8")).decode("ascii")
        if not token or not re.fullmatch(r"[A-Za-z0-9+/=]+", token):
            return False
        # Live check: TCP reachability to host:port (HTTP auth correctness can't be verified without endpoint path/behavior)
        return tcp_connect(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    # Look for URL with user:pass@
    # Keep it conservative: avoid trailing punctuation, whitespace
    pattern = re.compile(r"\bhttps?://[^\s/@:]+:[^\s/@]+@(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9\.\-]+):\d{1,5}\b")
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    outputs = []

    try:
        urls = find_basic_auth_urls(FILE_TEXT)
        for u in urls:
            ok = validate_basic_auth_url(u)
            outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid result(s) with one line
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)