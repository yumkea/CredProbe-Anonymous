import re
import sys
import base64
import json
from urllib.parse import urlparse

CONTENT = r"""Service Configuration Manual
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

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|test|example|dummy|changeme|change_me|your[_-]?(?:api)?key[_-]?here|todo|null|none|placeholder|sample)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if "<" in v and ">" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or "." not in u.hostname:
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[A-Fa-f0-9]{32,64}", key):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        if not re.search(r"sentry\.io$", u.hostname, re.IGNORECASE):
            return False
        return True
    except Exception:
        return False

def find_sentry_dsns(text: str):
    # conservative extraction: DSN-like URL with userinfo and numeric project id
    pat = re.compile(r"https?://[^\s/]+@[^\s/]+/\d{6,20}")
    return list(dict.fromkeys(m.group(0) for m in pat.finditer(text)))

def main():
    labels = []
    try:
        dsns = find_sentry_dsns(CONTENT)
        for dsn in dsns:
            ok = False
            try:
                ok = validate_sentry_dsn(dsn)
            except Exception:
                ok = False
            labels.append("[VALID]" if ok else "[INVALID]")

        if not labels:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(labels) + "\n")
    except Exception:
        # Must not crash; print INVALID to keep exit code 0
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()