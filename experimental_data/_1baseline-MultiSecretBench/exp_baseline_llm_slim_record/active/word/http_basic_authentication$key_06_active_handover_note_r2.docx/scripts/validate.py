import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd",
        "example", "sample", "placeholder", "<placeholder>", "xxx", "xxxx", "0000",
        "test", "password", "pass", "admin"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v or "your " in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return "[INVALID]"
        if not u.hostname or not u.port:
            return "[INVALID]"
        if u.username is None or u.password is None:
            return "[INVALID]"
        user = u.username
        pwd = u.password

        if len(user) < 1 or len(pwd) < 1:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"
        if len(pwd) < 8:
            return "[INVALID]"

        ok = tcp_check(u.hostname, int(u.port), timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: active
Exact Credential: http://testuser:TestPass123!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        found = []

        # Extract Basic Auth URL with embedded credentials
        for m in re.finditer(r'\bhttps?://[^\s/]+:[^\s/@]+@(?:\[[^\]]+\]|[A-Za-z0-9\.\-]+)(?::\d{1,5})?(?:/[^\s]*)?\b', text):
            found.append(m.group(0))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        # Deduplicate while preserving order
        seen = set()
        uniq = []
        for v in found:
            if v not in seen:
                seen.add(v)
                uniq.append(v)

        for url in uniq:
            sys.stdout.write(validate_basic_auth_url(url) + "\n")
    except Exception:
        # Must not crash; print INVALID for safety and exit 0
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()
    sys.exit(0)