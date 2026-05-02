import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if is_placeholder(u.username):
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", u.username):
            return False
        host = u.hostname or ""
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        if not re.search(r"\bo\d+\b", host):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    dsns = []
    pattern = re.compile(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/[\d]+")
    for m in pattern.finditer(text):
        cand = m.group(0).strip().rstrip(").,;")
        if "sentry.io" in cand:
            dsns.append(cand)
    return dsns

def main():
    try:
        file_text = (
            "Environment Access Onboarding Guide\n"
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

        dsns = extract_sentry_dsns(file_text)
        for dsn in dsns:
            findings.append(("sentry_dsn", dsn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in findings:
            ok = False
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()