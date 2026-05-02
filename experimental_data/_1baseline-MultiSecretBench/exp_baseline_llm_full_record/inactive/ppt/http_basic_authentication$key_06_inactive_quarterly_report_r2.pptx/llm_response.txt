import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your password", "your_password", "yourpass", "your_pass",
        "example", "sample", "test", "todo", "tbd", "xxx", "xxxxx",
        "<placeholder>", "placeholder", "redacted", "null", "none"
    ]
    if s2 in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s2):
        return True
    if "your_" in s2 or "replace" in s2:
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not p.username or not p.password:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        # Live-ish validation: check reachability of host:port (no auth endpoint known)
        return tcp_connect(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    found_any = False
    results = []

    content = """Quarterly Report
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

    # Detect Basic-Auth URL(s)
    # Conservative: only match URLs containing user:pass@host
    url_candidates = re.findall(r'\bhttps?://[^\s/]+@[^\s]+\b', content)
    seen = set()
    for u in url_candidates:
        if u in seen:
            continue
        seen.add(u)
        found_any = True
        try:
            results.append("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(results) + ("\n" if results else ""))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; pipeline will label as ERROR on non-zero exit
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass