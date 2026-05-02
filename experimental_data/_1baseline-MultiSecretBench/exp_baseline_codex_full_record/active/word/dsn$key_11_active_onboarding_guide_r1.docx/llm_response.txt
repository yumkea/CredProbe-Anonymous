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
        if ".ingest." not in p.hostname or "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        if len(p.username) < 16:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: active
Exact Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        dsn_pattern = re.compile(r'https?://[A-Za-z0-9]+@[-A-Za-z0-9_.]+/[\d]+')
        dsns = dsn_pattern.findall(text)
        for d in dsns:
            findings.append(("sentry_dsn", d))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "sentry_dsn":
                    print("[VALID]" if is_valid_sentry_dsn(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")