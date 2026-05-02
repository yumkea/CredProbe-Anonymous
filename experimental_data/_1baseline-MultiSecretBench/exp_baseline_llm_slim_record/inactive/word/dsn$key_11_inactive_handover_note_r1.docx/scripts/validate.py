import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s_l = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "inactive", "redacted", "replace_me"
    ]
    return any(p in s_l for p in placeholders) or s_l in placeholders

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or "." not in u.hostname:
            return False
        if not u.username:
            return False
        if u.password not in (None, ""):
            return False
        # Sentry DSN usually has /<project_id> path
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        # Key is typically hex; be a bit lenient but require reasonable length
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Project Handover Note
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

        dsn_pat = re.compile(r"https?://[^\s\"']+@[^/\s\"']+/\d+")
        for m in dsn_pat.finditer(text):
            dsn = m.group(0).strip()
            # tighten: must contain "sentry" in hostname
            try:
                host = urlparse(dsn).hostname or ""
            except Exception:
                host = ""
            if "sentry" not in host:
                continue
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
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()