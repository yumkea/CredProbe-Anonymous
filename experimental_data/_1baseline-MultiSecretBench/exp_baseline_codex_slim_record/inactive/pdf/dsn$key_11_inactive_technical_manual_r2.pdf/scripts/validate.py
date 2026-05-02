import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if not p.path or p.path == "/":
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        host_ok = re.match(r"^[A-Za-z0-9.-]+$", p.hostname or "") is not None
        key_ok = re.match(r"^[A-Fa-f0-9]{20,40}$", p.username or "") is not None
        return host_ok and key_ok
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Service Configuration Manual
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
        pattern = r"https://[A-Za-z0-9]+@[A-Za-z0-9.-]+/\d+"
        matches = re.findall(pattern, content)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for m in matches:
                print("[VALID]" if validate_sentry_dsn(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")