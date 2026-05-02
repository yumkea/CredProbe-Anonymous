import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or len(userinfo) < 8:
            return False
        if "." not in host:
            return False
        if not p.path or p.path == "/":
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        if "sentry.io" not in host:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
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
appearing in isolation."""
    dsn_pattern = re.compile(r'https://[^\s@]+@[^\s/]+/\d+')
    dsns = dsn_pattern.findall(text)
    for dsn in dsns:
        if is_valid_sentry_dsn(dsn):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")