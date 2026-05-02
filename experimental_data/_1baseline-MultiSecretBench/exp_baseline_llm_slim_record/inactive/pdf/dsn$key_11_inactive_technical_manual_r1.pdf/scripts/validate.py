import re
import sys
import base64
import json
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token here", "your_token_here", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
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
        if ":" in userinfo:
            public_key, secret = userinfo.split(":", 1)
            if not public_key or not secret:
                return False
        else:
            public_key = userinfo
        if not re.fullmatch(r"[a-f0-9]{16,64}", public_key.strip(), re.IGNORECASE):
            return False
        host = hostport.split(":", 1)[0].strip()
        if not host or "." not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = r"""Service Configuration Manual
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
        candidates = []

        # Sentry DSN detection (strict)
        dsn_re = re.compile(r"https?://[^\s'\"<>]+@[^\s'\"<>]+/\d{6,20}")
        for m in dsn_re.finditer(text):
            candidates.append(("sentry_dsn", m.group(0)))

        # Deduplicate while preserving order
        seen = set()
        items = []
        for typ, val in candidates:
            key = (typ, val)
            if key in seen:
                continue
            seen.add(key)
            items.append((typ, val))

        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in items:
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