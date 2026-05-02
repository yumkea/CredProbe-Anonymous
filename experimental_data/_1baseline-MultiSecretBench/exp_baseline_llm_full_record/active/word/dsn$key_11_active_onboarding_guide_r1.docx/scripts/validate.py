import re
import sys
import json
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key",
    "your_api_key", "yourapikey", "todo", "tbd", "<placeholder>", "placeholder",
    "example", "test", "dummy", "sample", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    v = re.sub(r'[\s\'"]+', "", v)
    return (v in PLACEHOLDERS) or ("your" in v and "key" in v) or ("changeme" in v) or (v.startswith("<") and v.endswith(">"))

def validate_sentry_dsn(dsn: str) -> bool:
    if not isinstance(dsn, str) or not dsn.strip():
        return False
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-f0-9]{32}", key):
            return False
        host = (u.hostname or "").strip()
        if not host:
            return False
        if ".ingest." not in host and not host.startswith("ingest."):
            return False
        if not re.search(r"\.sentry\.io$", host):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def detect_items(text: str):
    items = []

    # Sentry DSN
    for m in re.finditer(r"https?://[^\s\"'<>()]+@[^/\s\"'<>()]+/\d+", text):
        dsn = m.group(0).strip().rstrip(".,;")
        if "sentry.io" in dsn:
            items.append(("sentry_dsn", dsn))

    return items

def main():
    try:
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
        found = detect_items(content)
        if not found:
            print("[NOT_FOUND]")
            return

        any_printed = False
        for typ, val in found:
            ok = False
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
            any_printed = True

        if not any_printed:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; output INVALID on unexpected failure.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)