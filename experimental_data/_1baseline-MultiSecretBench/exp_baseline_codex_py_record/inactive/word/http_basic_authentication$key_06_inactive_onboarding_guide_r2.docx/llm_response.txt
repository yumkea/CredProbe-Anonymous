import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder", "none", "null"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        except Exception:
            # credential format is still valid but endpoint unreachable; treat as invalid for live check
            return False
        finally:
            s.close()
        return True
    except Exception:
        return False

def find_basic_auth_urls(text):
    pattern = r'https?://[^\s/@:]+:[^\s/@]+@[^\s]+'
    candidates = re.findall(pattern, text)
    clean = []
    for c in candidates:
        c = c.strip().rstrip('.,);]')
        clean.append(c)
    return clean

def main():
    try:
        content = """Environment Access Onboarding Guide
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
        findings = find_basic_auth_urls(content)
        if not findings:
            print("[NOT_FOUND]")
            return
        for item in findings:
            print("[VALID]" if validate_basic_auth_url(item) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()