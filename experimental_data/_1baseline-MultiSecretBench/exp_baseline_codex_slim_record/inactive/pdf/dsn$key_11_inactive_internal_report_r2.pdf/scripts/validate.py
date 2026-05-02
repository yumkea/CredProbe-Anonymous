import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path or not path.isdigit():
            return False
        if len(p.username) < 8:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    labels = []
    try:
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
appearing in isolation."""
        dsn_pattern = re.compile(r'https?://[^\s:@/]+@[^\s/]+/[\d]+')
        found = dsn_pattern.findall(text)
        for dsn in found:
            if is_valid_sentry_dsn(dsn):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
        if not labels:
            print("[NOT_FOUND]")
        else:
            for lbl in labels:
                print(lbl)
    except Exception:
        print("[INVALID]")