import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "redacted", "REDACTED".lower()
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        userinfo, hostport = u.netloc.split("@", 1)
        if not userinfo:
            return False
        public_key = userinfo.split(":", 1)[0]
        if not re.fullmatch(r"[a-f0-9]{32,}", public_key, re.IGNORECASE):
            return False
        host = hostport.split(":", 1)[0]
        if "." not in host or len(host) < 4:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    found = []
    # Sentry DSN
    for m in re.finditer(r"https?://[^\s]+sentry\.io/\d{3,}", text, re.IGNORECASE):
        found.append(("sentry_dsn", m.group(0).strip().rstrip(").,;\"'")))
    return found

def main():
    try:
        file_text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: inactive
Exact Credential:
https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        candidates = extract_candidates(file_text)

        if not candidates:
            print("[NOT_FOUND]")
            return

        for kind, value in candidates:
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()