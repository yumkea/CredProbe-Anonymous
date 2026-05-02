import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "xxx", "dummy",
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_password", "your_pass", "yourpass", "your_key", "your_api_key", "yourapikey"]):
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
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
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        # Live validation: check service reachability at host:port
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: active
Exact Credential: http://testuser:TestPass123!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

    try:
        m = re.search(r'Exact Credential:\s*(https?://[^\s]+)', content)
        if m:
            findings.append(("basic_auth_url", m.group(1).strip()))
    except Exception:
        pass

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")