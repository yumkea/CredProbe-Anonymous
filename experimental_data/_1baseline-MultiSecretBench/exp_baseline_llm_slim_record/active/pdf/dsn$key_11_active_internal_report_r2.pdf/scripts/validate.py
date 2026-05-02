import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "your password", "password", "pass", "secret",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "redacted", "dummy", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{4,}", v):
        return True
    if "your_" in v or "your-" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if not isinstance(dsn, str):
            return False
        dsn = dsn.strip()
        if len(dsn) < 20:
            return False
        if is_placeholder(dsn):
            return False
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if "sentry" not in u.hostname.lower():
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{8,64}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        # Organization id often appears like o123... in hostname subdomain; not strictly required,
        # but in this dataset it exists; accept both.
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    cands = []
    # Sentry DSN like https://<key>@o<org>.ingest*.sentry.io/<project>
    sentry_re = re.compile(r"https?://[^\s'\"<>]+@[^/\s'\"<>]*sentry[^/\s'\"<>]*/\d{6,20}")
    for m in sentry_re.finditer(text):
        cands.append(("sentry_dsn", m.group(0)))
    return cands

def main():
    try:
        file_text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: active
Exact Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry
.io/4510736758931456
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        # Normalize wrapped line breaks inside URLs
        normalized = re.sub(r"(\w)\n(\.)", r"\1\2", file_text)  # join "sentry\n.io" -> "sentry.io"
        normalized = re.sub(r":\s*\n", ":", normalized)
        normalized = re.sub(r"https?://[^\s]+(?:\n[^\s]+)+", lambda m: m.group(0).replace("\n", ""), normalized)

        candidates = extract_candidates(normalized)

        if not candidates:
            safe_print("[NOT_FOUND]")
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
            safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for unexpected errors.
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()