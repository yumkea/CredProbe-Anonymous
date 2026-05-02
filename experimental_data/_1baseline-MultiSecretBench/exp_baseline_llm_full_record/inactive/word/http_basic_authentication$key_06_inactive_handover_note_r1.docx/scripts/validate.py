import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_password", "your_pass",
        "your_api_key", "your_token", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "placeholder", "example", "sample", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 4:
            return False
        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        try:
            with socket.create_connection((host, int(port)), timeout=timeout):
                return True
        except OSError:
            return False
    except Exception:
        return False

def extract_basic_auth_urls(text: str):
    urls = []
    pattern = re.compile(r'\bhttps?://[^\s"\'<>]+')
    for m in pattern.finditer(text):
        u = m.group(0).rstrip(").,;")
        p = urlparse(u)
        if p.username is not None and p.password is not None:
            urls.append(u)
    return urls

def main():
    text = """Project Handover Note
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
    found_any = False
    outputs = []

    try:
        basic_urls = extract_basic_auth_urls(text)
        if basic_urls:
            found_any = True
            for u in basic_urls:
                try:
                    outputs.append("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")
                except Exception:
                    outputs.append("[INVALID]")
    except Exception:
        pass

    if not found_any:
        print("[NOT_FOUND]")
        return

    if not outputs:
        print("[INVALID]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)