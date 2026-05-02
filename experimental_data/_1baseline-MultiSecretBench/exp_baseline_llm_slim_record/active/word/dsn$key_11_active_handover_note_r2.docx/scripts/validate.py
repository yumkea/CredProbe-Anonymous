import re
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
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token", "your_token", "todo", "tbd", "xxx", "example", "<placeholder>",
        "placeholder", "test", "dummy", "sample", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 64:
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
        if ".sentry.io" not in host:
            return False
        if not re.search(r"\bingest\b", host):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        if not re.fullmatch(r"o\d{6,20}", (host.split(".")[0] if host else "")):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    cands = []
    # Sentry DSN
    for m in re.finditer(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/\d+", text):
        cands.append(("sentry_dsn", m.group(0)))
    return cands

def main():
    text = """Project Handover Note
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
        candidates = extract_candidates(text)
        # Deduplicate by value+type
        seen = set()
        uniq = []
        for t, v in candidates:
            k = (t, v)
            if k not in seen:
                seen.add(k)
                uniq.append((t, v))

        if not uniq:
            print("[NOT_FOUND]")
            return

        for t, v in uniq:
            try:
                if t == "sentry_dsn":
                    ok = validate_sentry_dsn(v)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; print something consistent with "per found item".
        # If extraction itself failed, treat as not found.
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()