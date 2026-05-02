import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", p.username):
            return False
        return True
    except Exception:
        return False

def main():
    content = """Environment Access Onboarding Guide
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
    try:
        findings = []
        dsn_pattern = re.compile(r"https://[a-fA-F0-9]{32}@[\w.-]*ingest[\w.-]*sentry\.io/\d+")
        for m in dsn_pattern.finditer(content):
            findings.append(("sentry_dsn", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()