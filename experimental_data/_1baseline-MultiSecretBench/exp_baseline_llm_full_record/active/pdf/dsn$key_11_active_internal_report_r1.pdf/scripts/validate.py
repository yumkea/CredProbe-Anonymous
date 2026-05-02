import re
import sys
import base64
import json
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "sample", "none", "null"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if is_placeholder(dsn):
            return False
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        userinfo, host = u.netloc.split("@", 1)
        if not userinfo:
            return False
        if ":" in userinfo:
            public_key = userinfo.split(":", 1)[0]
        else:
            public_key = userinfo
        if not re.fullmatch(r"[a-fA-F0-9]{32}", public_key or ""):
            return False
        if not host or "." not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path or ""):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    cands = []
    # Sentry DSN (allow line breaks around domain)
    dsn_pattern = re.compile(
        r"https?://[0-9a-fA-F]{32}@[\w\.-]+/[\d]{6,20}"
    )
    for m in dsn_pattern.finditer(text):
        cands.append(("sentry_dsn", m.group(0)))

    # Also attempt to reconstruct DSN split by whitespace/newlines around domain pieces
    # Specific to observed formatting: "ingest....sentry\n.io"
    join_text = re.sub(r"\s+", "", text)
    for m in dsn_pattern.finditer(join_text):
        cands.append(("sentry_dsn", m.group(0)))

    # De-duplicate while preserving order
    seen = set()
    out = []
    for t, v in cands:
        if (t, v) not in seen:
            seen.add((t, v))
            out.append((t, v))
    return out

FILE_TEXT = """Internal Incident Review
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

def main():
    try:
        candidates = extract_candidates(FILE_TEXT)
        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in candidates:
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID (pipeline will mark ERROR only on non-zero exit)
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()