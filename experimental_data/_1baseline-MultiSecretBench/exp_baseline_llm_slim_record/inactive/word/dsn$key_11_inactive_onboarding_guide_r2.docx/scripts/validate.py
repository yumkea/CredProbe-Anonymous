import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
    "example", "test", "dummy", "sample", "replace_me", "replace-me", "password"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    if v in {"null", "none", "nil"}:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc:
            return False
        if not u.username:
            return False
        if u.password is not None and u.password != "":
            return False
        host = u.hostname or ""
        if "sentry.io" not in host:
            return False
        if not (host.startswith("o") and ".ingest." in host):
            return False
        path = (u.path or "").strip("/")
        if not path.isdigit():
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{8,64}", key):
            return False
        if len(key) < 16:
            return False
        return True
    except Exception:
        return False

def find_sentry_dsns(text: str):
    dsns = []
    # Strict DSN-like pattern: http(s)://<hex>@o<digits>.<ingest subdomain>.sentry.io/<digits>
    pattern = re.compile(r"https?://[a-fA-F0-9]{8,64}@o\d+\.[A-Za-z0-9.-]*sentry\.io/\d+")
    for m in pattern.finditer(text or ""):
        dsns.append(m.group(0))
    # Deduplicate preserving order
    seen = set()
    out = []
    for d in dsns:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out

def main():
    try:
        content = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: inactive
Exact Credential: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        found_any = False
        outputs = []

        dsns = find_sentry_dsns(content)
        if dsns:
            for dsn in dsns:
                found_any = True
                outputs.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; treat as invalid finding if anything was expected, else NOT_FOUND.
        # Since we cannot be sure, print INVALID (conservative for pipeline stability).
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()