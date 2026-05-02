import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "your_password", "password", "passw0rd", "example",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "sample", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*\-_\.\s]{3,}", v or ""):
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
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.port is None:
            return "[INVALID]"
        user = p.username
        pwd = p.password
        if not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"
        if len(pwd) < 8:
            return "[INVALID]"
        # Live validation: port reachability as minimal online check
        if tcp_check(p.hostname, int(p.port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []
    # URL-embedded basic auth
    for m in re.finditer(r'https?://[^\s<>"\']+', text):
        u = m.group(0).rstrip('.,);]')
        if "@" in u and "://" in u:
            # Require userinfo before @
            try:
                p = urlparse(u)
                if p.username and p.password and p.hostname:
                    found.append(("basic_auth_url", u))
            except Exception:
                pass
    return found

def main():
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
    secrets = extract_secrets(text)
    if not secrets:
        print("[NOT_FOUND]")
        return

    for typ, val in secrets:
        if typ == "basic_auth_url":
            print(validate_basic_auth_url(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID per detected item is unknown here, so be conservative.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)