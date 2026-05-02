import re
import json
import base64
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
        "your token here", "your_token_here", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False

        userinfo, hostport = p.netloc.rsplit("@", 1)
        if ":" in userinfo:
            public_key, _ = userinfo.split(":", 1)
        else:
            public_key = userinfo

        if not public_key or not re.fullmatch(r"[0-9a-fA-F]{8,64}", public_key):
            return False

        host = hostport.split(":", 1)[0]
        if not host or "." not in host:
            return False

        path = (p.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False

        return True
    except Exception:
        return False

def extract_candidates(text: str):
    found = []
    for m in re.finditer(r"https?://[^\s\"'<>()]+", text):
        url = m.group(0).rstrip(".,;)")
        if "sentry" in url.lower() and "@" in url:
            found.append(("sentry_dsn", url))
    return found

def main():
    try:
        text = """Environment Access Onboarding Guide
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
        candidates = extract_candidates(text)

        if not candidates:
            print("[NOT_FOUND]")
            return

        for ctype, val in candidates:
            ok = False
            try:
                if ctype == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()