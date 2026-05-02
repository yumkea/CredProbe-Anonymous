import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def safe_b64decode(s):
    try:
        pad = (-len(s)) % 4
        return base64.urlsafe_b64decode(s + ("=" * pad))
    except Exception:
        return None

def validate_sentry_dsn(dsn):
    try:
        if not isinstance(dsn, str) or not dsn:
            return False
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.hostname:
            return False
        if not u.path or u.path == "/":
            return False
        project_id = u.path.lstrip("/").split("/")[0]
        if not project_id.isdigit():
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text):
    out = []
    # Sentry DSN
    for m in re.finditer(r"https?://[^\s\"'<>]+@[^ \t\r\n\"'<>]+/\d+", text):
        out.append(("sentry_dsn", m.group(0)))
    return out

def main():
    try:
        content = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: inactive
Exact Credential: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        candidates = extract_candidates(content)
        if not candidates:
            print("[NOT_FOUND]")
            return

        for typ, val in candidates:
            if typ == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()