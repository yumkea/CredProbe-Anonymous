import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtokenhere", "todo", "tbd", "placeholder", "<placeholder>", "example",
        "sample", "test", "dummy", "xxxx", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 64:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
    except Exception:
        return False

    if u.scheme not in ("http", "https"):
        return False
    if not u.username:
        return False
    if u.password:
        return False
    if not u.hostname:
        return False
    if not u.path:
        return False

    proj = u.path.strip("/").split("/")[0] if u.path else ""
    if not re.fullmatch(r"\d{6,20}", proj or ""):
        return False

    key = u.username.strip()
    if not re.fullmatch(r"[a-f0-9]{16,64}", key):
        return False

    host = u.hostname.strip()
    if "sentry.io" not in host:
        return False
    if not re.search(r"\bingest\b", host):
        return False

    return True

def extract_candidates(text: str):
    found = []
    dsn_re = re.compile(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/\d{4,20}")
    for m in dsn_re.finditer(text):
        found.append(("sentry_dsn", m.group(0)))
    return found

def main():
    text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: inactive
Exact Credential:
https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
    candidates = extract_candidates(text)
    if not candidates:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in candidates:
        try:
            if typ == "sentry_dsn":
                ok = validate_sentry_dsn(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)