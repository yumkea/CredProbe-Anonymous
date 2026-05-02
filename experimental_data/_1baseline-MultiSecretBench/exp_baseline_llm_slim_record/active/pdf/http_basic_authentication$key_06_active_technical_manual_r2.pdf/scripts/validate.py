import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "xxxxx", "todo", "<placeholder>", "placeholder",
        "example", "test", "sample", "dummy", "pass", "password", "admin", "user", "username"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key", "your-password", "your_password", "yourpass", "youruser", "your_user"]):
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
        if not p.username or not p.password:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        # Live validation: TCP reachability to host:port (service-specific auth cannot be verified generically)
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def extract_targets(text: str):
    targets = []
    # Prefer under-reporting: only extract the explicit "Exact Credential:" line
    m = re.search(r'Exact Credential:\s*(\S+)', text)
    if m:
        val = m.group(1).strip()
        if val.startswith("http://") or val.startswith("https://"):
            targets.append(("basic_auth_url", val))
    return targets

def main():
    text = """Service Configuration Manual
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
    targets = extract_targets(text)
    if not targets:
        print("[NOT_FOUND]")
        return

    for ttype, val in targets:
        try:
            if ttype == "basic_auth_url":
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
        print("[INVALID]")