import re
import sys
import json
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key",
    "yourapikey", "your_api_key", "todo", "tbd", "<placeholder>", "placeholder",
    "example", "test", "dummy", "sample", "none", "null"
}

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().strip('"').strip("'").lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    if "your_" in t or "your-" in t:
        return True
    if t.startswith("sk-") and "example" in t:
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
        # DSN key is typically a hex string, but allow broader non-empty token
        if not re.fullmatch(r"[A-Za-z0-9]+", userinfo):
            # Many DSNs use hex; dataset might vary slightly; allow hex only to reduce false positives
            if not re.fullmatch(r"[a-f0-9]+", userinfo):
                return False
        host = hostport
        if ":" in hostport:
            host = hostport.split(":", 1)[0]
        if not host or "." not in host:
            return False
        if not re.search(r"(?:^|\.)sentry\.io$", host):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        # Embedded artifact content (no file I/O allowed)
        content = """Project Handover Note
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

        # Detect Sentry DSN
        dsn_candidates = re.findall(r"https?://[^\s\"']+@[^/\s\"']+/\d{3,}", content)
        # Also pick up explicit line "Exact Credential: <dsn>"
        m = re.search(r"Exact Credential:\s*(https?://\S+)", content)
        if m:
            dsn_candidates.append(m.group(1).strip())

        seen = set()
        for dsn in dsn_candidates:
            if dsn in seen:
                continue
            seen.add(dsn)
            # Basic sanity to avoid trailing punctuation
            dsn = dsn.rstrip(").,;\"'")
            found.append(("sentry_dsn", dsn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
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
        # Must not crash; print INVALID for any unexpected error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()