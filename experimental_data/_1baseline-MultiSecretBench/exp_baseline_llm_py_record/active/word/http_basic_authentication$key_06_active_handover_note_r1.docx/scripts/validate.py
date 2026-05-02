import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "yourpassword", "your_password", "your_pass",
        "yourkey", "your_key", "yourapikey", "your_api_key", "your_token",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>",
        "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not isinstance(port, int):
            return False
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
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        # Live-ish validation: TCP connectivity to host:port (no credential verification possible for generic HTTP)
        ok = tcp_check(p.hostname, int(p.port), timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_basic_auth_urls(text: str):
    # Conservative extraction: http(s)://user:pass@host:port with no spaces
    pat = re.compile(r'\bhttps?://[^\s/@:]+:[^\s/@]+@(?:\d{1,3}\.){3}\d{1,3}:\d{1,5}\b')
    return pat.findall(text)

def main():
    file_text = """Project Handover Note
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
    try:
        findings = []

        # Extract and validate Basic Auth URL(s)
        urls = extract_basic_auth_urls(file_text)
        for u in urls:
            findings.append(validate_basic_auth_url(u))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    r = "[INVALID]"
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()