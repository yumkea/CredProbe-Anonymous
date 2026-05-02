import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "your token", "your_token",
        "your password", "your_password", "yoursecret", "your_secret", "yourapikey",
        "your_api_key", "your api key", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in placeholders):
        if len(v) <= 32:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    if not dsn.lower().startswith(("http://", "https://")):
        return False
    try:
        u = urlparse(dsn)
    except Exception:
        return False

    if u.scheme not in ("http", "https"):
        return False
    if not u.netloc or "@" not in u.netloc:
        return False

    userinfo, hostport = u.netloc.split("@", 1)
    if not userinfo:
        return False
    if ":" in userinfo:
        public_key, _ = userinfo.split(":", 1)
    else:
        public_key = userinfo

    if not public_key or is_placeholder(public_key):
        return False

    if not re.fullmatch(r"[a-fA-F0-9]{16,64}", public_key):
        return False

    host = hostport
    if ":" in hostport:
        host, port_str = hostport.rsplit(":", 1)
        if not port_str.isdigit():
            return False

    if not host:
        return False

    path = (u.path or "").strip("/")
    if not path or not re.fullmatch(r"\d{3,20}", path):
        return False

    return True

def detect_values(text: str):
    found = []

    sentry_pat = re.compile(r"https?://[^\s\"'>]+sentry\.io/\d{3,20}", re.IGNORECASE)
    for m in sentry_pat.finditer(text):
        found.append(("sentry_dsn", m.group(0)))

    return found

def main():
    text = """Internal Incident Review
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

    found = detect_values(text)

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)