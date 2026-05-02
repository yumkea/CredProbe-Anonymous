import re
import sys
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if v in {"", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "todo", "tbd", "placeholder", "<placeholder>", "example", "test"}:
        return True
    if any(tok in v for tok in ["your_", "replace", "dummy", "sample", "example", "<", ">"]):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.username or not p.password or not p.hostname:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    try:
        port = p.port
    except Exception:
        port = None
    if port is None:
        port = 443 if p.scheme == "https" else 80
    user = unquote(p.username)
    pwd = unquote(p.password)
    if len(user) < 1 or len(pwd) < 4:
        return False
    if not tcp_reachable(p.hostname, int(port), timeout=5.0):
        return False
    return True

def main():
    found = []

    text = r"""Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: inactive
Exact Credential: http://testuser:TestPass124!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    try:
        m = re.search(r'Exact Credential:\s*(https?://[^\s]+)', text)
        if m:
            url = m.group(1).strip()
            found.append(("basic_auth_url", url))
    except Exception:
        pass

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        try:
            if typ == "basic_auth_url":
                ok = validate_basic_auth_url(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)