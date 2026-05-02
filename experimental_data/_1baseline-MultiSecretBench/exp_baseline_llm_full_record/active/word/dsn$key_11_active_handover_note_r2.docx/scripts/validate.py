import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-key-here", "your token here",
        "your_api_key_here", "your api key here", "todo", "tbd", "example", "test",
        "<placeholder>", "placeholder", "xxx", "redacted", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= len(p) + 5:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if ".ingest." not in u.hostname or not u.hostname.endswith(".sentry.io"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-f0-9]{32}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        if not u.hostname.startswith("o") or not re.match(r"^o\d+\.", u.hostname):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsn(text: str):
    # Strict-ish Sentry DSN: https://<32hex>@o<digits>.ingest.<region>.sentry.io/<project_id>
    pat = re.compile(r"https?://[a-f0-9]{32}@o\d+\.ingest\.[a-z0-9-]+\.sentry\.io/\d{6,20}", re.IGNORECASE)
    return pat.findall(text)

def main():
    try:
        file_text = (
            "Project Handover Note\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: Sentry DSN\n"
            "Status Label: active\n"
            "Exact Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        findings = []
        for dsn in extract_sentry_dsn(file_text):
            findings.append(("sentry_dsn", dsn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected exception
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()