import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


FILE_TEXT = r"""Service Configuration Manual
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


PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "todo", "tbd", "example", "sample", "test", "xxxx", "xxx", "<placeholder>",
    "placeholder", "redacted", "dummy", "null", "none"
}


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[xX\*]{4,}", v or ""):
        return True
    if "your" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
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
        # userinfo@host
        userinfo, host = u.netloc.rsplit("@", 1)
        if not userinfo:
            return False
        # DSN key is typically hex-like; allow broader but require reasonable token chars
        if not re.fullmatch(r"[A-Za-z0-9]+", userinfo):
            return False
        if len(userinfo) < 16:
            return False
        if not host or "." not in host:
            return False
        # path should include project id numeric
        project = (u.path or "").lstrip("/")
        if not re.fullmatch(r"\d{6,}", project):
            return False
        return True
    except Exception:
        return False


def extract_sentry_dsns(text: str):
    # Conservative: only match explicit sentry-like DSN with @ and numeric project id in path
    pattern = re.compile(r"https?://[A-Za-z0-9]+@[^ \t\r\n/]+/\d{6,}")
    return list(dict.fromkeys(m.group(0) for m in pattern.finditer(text)))


def main():
    try:
        found = []

        dsns = extract_sentry_dsns(FILE_TEXT)
        for dsn in dsns:
            found.append(("sentry_dsn", dsn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected failure
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()