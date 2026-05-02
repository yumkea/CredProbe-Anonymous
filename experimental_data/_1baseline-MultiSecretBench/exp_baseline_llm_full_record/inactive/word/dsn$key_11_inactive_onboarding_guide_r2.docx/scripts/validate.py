import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if not t:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your api key",
        "your_token_here", "your token here", "todo", "tbd", "xxx", "example",
        "<placeholder>", "{placeholder}", "test", "dummy", "sample"
    ]
    return any(p in t for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    u = urlparse(dsn.strip())
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if not re.search(r"(?:^|\.)sentry\.io$", u.hostname) and "sentry.io" not in u.hostname:
        return False
    if not u.username:
        return False
    if not re.fullmatch(r"[a-f0-9]{20,}", u.username.lower()):
        return False
    path = (u.path or "").strip("/")
    if not path or not re.fullmatch(r"\d{6,}", path):
        return False
    if u.password or u.query or u.fragment:
        return False
    return True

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
        candidates = []

        # Sentry DSN
        for m in re.finditer(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/\d{3,}", content):
            candidates.append(("sentry_dsn", m.group(0).strip()))

        # De-duplicate while preserving order
        seen = set()
        items = []
        for typ, val in candidates:
            key = (typ, val)
            if key not in seen:
                seen.add(key)
                items.append((typ, val))

        if not items:
            print("[NOT_FOUND]")
            return

        for typ, val in items:
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; if something unexpected happens, emit INVALID (not ERROR)
        print("[INVALID]")

if __name__ == "__main__":
    main()