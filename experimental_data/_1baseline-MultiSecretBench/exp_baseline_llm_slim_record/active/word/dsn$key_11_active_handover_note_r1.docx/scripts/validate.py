import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "test", "dummy", "sample", "replace_me", "replace-me",
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{32,64}", key):
            return False
        host = u.hostname or ""
        if not host:
            return False
        if ".ingest." not in host and not host.endswith(".ingest.sentry.io") and "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not path:
            return False
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        if u.password not in (None, ""):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    found = []
    dsn_pat = re.compile(r"https?://[^\s<>\"]+@[^/\s]+/\d{3,20}")
    for m in dsn_pat.finditer(text):
        val = m.group(0).strip().rstrip(").,;")
        if "sentry" in val.lower():
            found.append(("sentry_dsn", val))
    return found

def main():
    try:
        content = """Project Handover Note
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
        candidates = extract_candidates(content)
        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in candidates:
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
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()