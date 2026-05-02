import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
    "<placeholder>", "placeholder", "example", "test", "todo", "null", "none"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.startswith("example") or v.endswith("example"):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if "sentry" not in u.hostname.lower():
        return False
    if not u.username:
        return False
    # Sentry key is typically 32 hex chars; allow 20-64 hex to be lenient
    if not re.fullmatch(r"[0-9a-fA-F]{20,64}", u.username):
        return False
    # Path should include project id
    path = (u.path or "").strip("/")
    if not path or not re.fullmatch(r"\d{6,20}", path):
        return False
    return True

def extract_sentry_dsn_from_text(text: str):
    # The file shows a line break splitting the host around ".io"
    normalized = re.sub(r"\s+", "", text)
    # Match a Sentry DSN; accept hosts like o123.ingest.us.sentry.io
    m = re.search(r"https?://[0-9a-fA-F]{20,64}@[^/]+sentry[^/]+/\d{6,20}", normalized)
    if m:
        return m.group(0)
    return None

def main():
    text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: active
Exact Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry
.io/4510736758931456
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
    findings = []

    dsn = extract_sentry_dsn_from_text(text)
    if dsn:
        findings.append(("sentry_dsn", dsn))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    # Validate each finding and print one label per line
    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid output(s). If nothing printed yet, print one INVALID.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)