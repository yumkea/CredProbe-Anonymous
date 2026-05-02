import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your_password", "password", "pass", "passwd", "pwd", "secret", "token",
        "apikey", "api_key", "example", "test", "todo", "tbd", "xxx", "<placeholder>"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s is not None:
                s.close()
        except Exception:
            pass

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def extract_basic_auth_urls(text: str):
    # Conservative: only http(s)://user:pass@host:port (requires explicit port)
    pattern = re.compile(r'\bhttps?://[^:\s/@]{1,64}:[^@\s]{1,128}@(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9.-]+):\d{2,5}\b')
    return pattern.findall(text)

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

        urls = extract_basic_auth_urls(file_text)
        # Also allow exact credential line extraction (most precise)
        m = re.search(r'Exact Credential:\s*(https?://\S+)', file_text)
        if m:
            cand = m.group(1).strip()
            if cand not in urls:
                urls.append(cand)

        for u in urls:
            findings.append(("basic_auth_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            ok = validate_basic_auth_url(val)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid evidence rather than pipeline [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()