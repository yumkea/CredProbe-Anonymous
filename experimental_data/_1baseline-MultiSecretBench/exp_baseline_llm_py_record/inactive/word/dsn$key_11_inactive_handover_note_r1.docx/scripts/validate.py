import re
import sys
import base64
import json
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "yourtokenhere", "your_token_here", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "{placeholder}", "xxx", "xxxx", "notset", "none", "null"
    ]
    if v in placeholders:
        return True
    if "placeholder" in v or "example" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if not u.username:
        return False
    if u.password:
        return False
    if not u.path or u.path == "/":
        return False
    project = u.path.strip("/")

    if not re.fullmatch(r"\d{3,20}", project):
        return False

    key = u.username.strip()
    if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
        return False

    host = u.hostname.lower()
    if "sentry.io" not in host:
        return False

    if "ingest" not in host and "inges" not in host:
        return False

    return True

def main():
    try:
        content = """Project Handover Note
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

        # Sentry DSN detection
        dsn_re = re.compile(r"https?://[^\s<>\"]+@[^/\s<>\"]+/[0-9]{3,20}")
        for m in dsn_re.finditer(content):
            dsn = m.group(0).strip().rstrip(").,;")
            found.append(("sentry_dsn", dsn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            try:
                if kind == "sentry_dsn":
                    if is_placeholder(val):
                        sys.stdout.write("[INVALID]\n")
                    else:
                        sys.stdout.write("[VALID]\n" if validate_sentry_dsn(val) else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; output invalid for safety
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()