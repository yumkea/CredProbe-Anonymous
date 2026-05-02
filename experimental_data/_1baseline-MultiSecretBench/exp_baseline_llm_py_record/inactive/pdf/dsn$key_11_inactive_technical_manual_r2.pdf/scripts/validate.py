import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikey",
        "placeholder", "<placeholder>", "todo", "example", "test", "xxx", "redacted", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "insert_", "replace_", "sample_", "example_"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    s = dsn.strip()
    if is_placeholder(s):
        return False
    try:
        u = urlparse(s)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if u.password not in (None, ""):
            return False
        project_id = u.path.strip("/")

        # Public key in DSN is typically 32 hex chars, but some deployments may vary.
        # Use a slightly lenient but still structured check.
        key = u.username
        if not (16 <= len(key) <= 64):
            return False
        if not re.fullmatch(r"[A-Za-z0-9]+", key):
            return False

        if not re.fullmatch(r"\d{6,}", project_id or ""):
            return False

        # Host should resemble sentry domain
        if "sentry" not in (u.hostname.lower()):
            return False

        return True
    except Exception:
        return False

def main():
    findings = []

    text = """Service Configuration Manual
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

    # Extract Sentry DSN candidates
    dsn_candidates = []
    for m in re.finditer(r"https?://[^\s]+@[^/\s]+/\d+", text):
        dsn_candidates.append(m.group(0).strip())

    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for c in dsn_candidates:
        if c not in seen:
            uniq.append(c)
            seen.add(c)

    for dsn in uniq:
        ok = validate_sentry_dsn(dsn)
        findings.append(ok)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected errors, mark as invalid (best-effort)
        print("[INVALID]")
        sys.exit(0)