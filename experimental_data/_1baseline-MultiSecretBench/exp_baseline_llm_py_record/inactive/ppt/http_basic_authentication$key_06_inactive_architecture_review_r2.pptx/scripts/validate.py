import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "changeit", "default", "example", "sample", "test",
    "your_key_here", "yourapikeyhere", "your_api_key_here", "yourtokenhere", "your_token_here",
    "todo", "tbd", "xxx", "xxxxx", "password", "pass", "<placeholder>", "placeholder"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*#\-_]{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    # Format validation + live reachability check (TCP connect to host:port)
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False

        user = p.username
        pw = p.password
        if not user or pw is None:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False
        if len(pw) < 6:
            return False

        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        return tcp_reachable(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def extract_basic_auth_urls(text: str):
    # Look for URLs containing user:pass@
    # Avoid trailing punctuation
    pattern = re.compile(r'\bhttps?://[^\s<>"\']+:[^\s<>"\']+@[^\s<>"\']+')
    candidates = []
    for m in pattern.finditer(text):
        u = m.group(0).rstrip(").,;]")
        candidates.append(u)
    # de-dup preserving order
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    try:
        file_text = """Architecture Review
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
        findings = []

        basic_urls = extract_basic_auth_urls(file_text)
        for u in basic_urls:
            findings.append(("basic_auth_url", u))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, val in findings:
            ok = validate_basic_auth_url(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; print INVALID for any unexpected error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()