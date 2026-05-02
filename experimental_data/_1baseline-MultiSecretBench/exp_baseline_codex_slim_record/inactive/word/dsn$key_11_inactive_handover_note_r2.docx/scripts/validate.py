import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if ".sentry.io" not in p.hostname and ".ingest.sentry.io" not in p.hostname and ".inges.us.sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        if len(p.username) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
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
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        dsn_pattern = r'https?://[A-Za-z0-9]+@[A-Za-z0-9\.\-]+/\d+'
        dsns = re.findall(dsn_pattern, content)
        for dsn in dsns:
            results.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()