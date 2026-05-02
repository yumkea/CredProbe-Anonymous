import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or not p.path:
            return False
        if "@" not in p.netloc:
            return False
        public_key, host = p.netloc.split("@", 1)
        if not public_key or len(public_key) < 8:
            return False
        if not re.fullmatch(r"[A-Za-z0-9]+", public_key):
            return False
        if "." not in host:
            return False
        project_id = p.path.strip("/")
        if not project_id.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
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
        dsn_pattern = r'https?://[A-Za-z0-9]+@[A-Za-z0-9._-]+/\d+'
        for m in re.finditer(dsn_pattern, text):
            findings.append(("sentry_dsn", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "sentry_dsn":
                print("[VALID]" if is_valid_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()