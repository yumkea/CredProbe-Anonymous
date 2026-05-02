import re
import sys
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if any(p in low for p in ["your_", "replace_me", "insert_", "enter_", "changeit"]):
        return True
    if re.fullmatch(r"x{3,}", low) is not None:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        if not url or is_placeholder(url):
            return False
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.port is None:
            return False
        if not p.username or not p.password:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        # Live-ish validation: at least confirm target host:port is reachable.
        return tcp_reachable(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def detect_secrets(text: str):
    findings = []

    # Basic Auth URL embedded user:pass@host:port
    # Strictly capture http(s)://user:pass@host:port with minimal whitespace
    for m in re.finditer(r'\bhttps?://[^\s/@:]+:[^\s/@]+@(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9\.\-]+):\d{2,5}\b', text):
        findings.append(("basic_auth_url", m.group(0)))

    return findings

def main():
    try:
        content = (
            "Internal Incident Review\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: HTTP Basic Auth URL\n"
            "Status Label: active\n"
            "Exact Credential: http://testuser:TestPass123!@219.223.206.186:11451\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        secrets = detect_secrets(content)
        if not secrets:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in secrets:
            try:
                if typ == "basic_auth_url":
                    ok = validate_basic_auth_url(val)
                else:
                    ok = False
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()