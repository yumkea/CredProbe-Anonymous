import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or len(userinfo) < 8:
            return False
        if "." not in host:
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        return True
    except Exception:
        return False

def find_sentry_dsns(text: str):
    pattern = re.compile(r'https?://[^\s\'"]+@[^\s\'"]+/[0-9]+')
    return pattern.findall(text)

if __name__ == "__main__":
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
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        findings = find_sentry_dsns(content)
        if not findings:
            print("[NOT_FOUND]")
        else:
            for dsn in findings:
                print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
    except Exception:
        print("[INVALID]")