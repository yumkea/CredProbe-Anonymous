import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or len(p.username) < 8:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname and ".sentry." not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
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
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        dsn_pattern = re.compile(r'https?://[^\s:@/]+@[^\s/]+/\d+')
        for m in dsn_pattern.finditer(text):
            findings.append(("sentry_dsn", m.group(0)))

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