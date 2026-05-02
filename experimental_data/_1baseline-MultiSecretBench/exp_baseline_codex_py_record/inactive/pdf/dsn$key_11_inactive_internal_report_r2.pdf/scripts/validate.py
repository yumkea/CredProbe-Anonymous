import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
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
        host_ok = ("sentry.io" in p.hostname) or ("sentry." in p.hostname)
        if not host_ok:
            return False
        key_ok = re.fullmatch(r"[A-Fa-f0-9]{20,40}", p.username) is not None
        if not key_ok:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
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
appearing in isolation.
"""
        dsn_pattern = re.compile(r"https://[A-Za-z0-9]+@[A-Za-z0-9.\-]+/\d+")
        for m in dsn_pattern.findall(text):
            findings.append(("sentry_dsn", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            if t == "sentry_dsn":
                print("[VALID]" if is_valid_sentry_dsn(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()