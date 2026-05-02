import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token here", "todo", "tbd", "xxx", "example", "sample", "<placeholder>",
        "placeholder", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "your-", "replace_me"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", key):
            return False
        host = u.hostname or ""
        if "." not in host:
            return False
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        if u.password not in (None, ""):
            return False
        if u.query or u.fragment:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Environment Access Onboarding Guide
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
        found = []

        # Sentry DSN extraction (strict)
        dsn_matches = re.findall(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/\d{6,20}", text)
        for dsn in dsn_matches:
            # avoid trailing punctuation
            dsn = dsn.rstrip(").,;]")
            if dsn not in found:
                found.append(dsn)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for dsn in found:
            ok = validate_sentry_dsn(dsn)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID per item if any known, else INVALID
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()