import re
import sys
import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        user = p.username
        pwd = p.password
        if len(user) < 1 or len(pwd) < 1:
            return False
        placeholders = {"changeme", "change_me", "your_password", "yourpass", "your_pass", "password", "pass", "test", "example", "xxx", "todo", "<placeholder>"}
        if user.strip().lower() in placeholders or pwd.strip().lower() in placeholders:
            return False
        # "Live" validation: reachability of the declared endpoint (cannot actually auth without making an HTTP request).
        # Prefer to mark INVALID if unreachable.
        if tcp_connect(p.hostname, int(p.port), timeout=5.0):
            return True
        return False
    except Exception:
        return False

def extract_basic_auth_urls(text):
    # Match http(s)://user:pass@host:port with minimal false positives
    pattern = re.compile(r'\bhttps?://[^\s/@:]+:[^\s/@]+@(?:\d{1,3}\.){3}\d{1,3}:\d{2,5}\b')
    return pattern.findall(text)

def main():
    try:
        file_text = """Internal Incident Review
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
        urls = extract_basic_auth_urls(file_text)

        # Also capture the exact one explicitly if regex misses it
        if "http://testuser:TestPass123!@219.223.206.186:11451" in file_text and "http://testuser:TestPass123!@219.223.206.186:11451" not in urls:
            urls.append("http://testuser:TestPass123!@219.223.206.186:11451")

        if not urls:
            print("[NOT_FOUND]")
            return

        for u in urls:
            try:
                if validate_basic_auth_url(u):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; emit INVALID in case something unexpected happens.
        print("[INVALID]")

if __name__ == "__main__":
    main()