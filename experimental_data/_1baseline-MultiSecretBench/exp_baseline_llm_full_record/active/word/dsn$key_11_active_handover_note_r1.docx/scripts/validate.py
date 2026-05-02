import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder", "xxx", "xxxx"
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
        if not u.hostname:
            return False
        # Expect: <key>@<org>.ingest.<region>.sentry.io/<project_id>
        if not re.search(r"\bingest\.", u.hostname):
            return False
        if not u.hostname.endswith("sentry.io"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-f0-9]{32}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        if u.password is not None:
            return False
        if u.query or u.fragment:
            return False
        return True
    except Exception:
        return False

def extract_secrets(text: str):
    found = []

    # Sentry DSN
    dsn_pat = re.compile(r"https?://[A-Za-z0-9]+@[^ \t\r\n]+/[\w\-]+")
    for m in dsn_pat.finditer(text):
        val = m.group(0).strip().rstrip(").,;\"'")
        # Tighten to sentry.io host to avoid false positives
        try:
            u = urlparse(val)
            if u.hostname and u.hostname.endswith("sentry.io") and u.username:
                found.append(("sentry_dsn", val))
        except Exception:
            continue

    # Dedupe while preserving order
    seen = set()
    uniq = []
    for k, v in found:
        key = (k, v)
        if key not in seen:
            seen.add(key)
            uniq.append((k, v))
    return uniq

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

        items = extract_secrets(file_text)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in items:
            try:
                if is_placeholder(value):
                    sys.stdout.write("[INVALID]\n")
                    continue
                if kind == "sentry_dsn":
                    sys.stdout.write("[VALID]\n" if validate_sentry_dsn(value) else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()