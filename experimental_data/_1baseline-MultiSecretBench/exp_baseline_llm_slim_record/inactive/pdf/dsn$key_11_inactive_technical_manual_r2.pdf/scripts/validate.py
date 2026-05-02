import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy", "null", "none"
    ]
    return any(p in v for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if u.password not in (None, ""):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        host = u.hostname.lower()
        if ".sentry.io" not in host:
            return False
        # Accept common Sentry DSN host patterns, but don't be too strict
        if not re.search(r"(ingest|inges)\.", host) and "sentry.io" in host:
            # Still allow, but prefer "ingest."-like subdomain when present
            pass
        return True
    except Exception:
        return False

def main():
    try:
        text = r"""Service Configuration Manual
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
        dsns = re.findall(r"https?://[^\s'\"<>]+@[^/\s'\"<>]+/\d+", text)
        found_any = False
        for dsn in dsns:
            found_any = True
            ok = validate_sentry_dsn(dsn)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected runtime issue.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()