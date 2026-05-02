import re
import sys
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        # public key usually 32 hex chars
        if not re.fullmatch(r"[a-f0-9]{32}", u.username.strip()):
            return False
        host = u.hostname or ""
        if not host:
            return False
        if ".ingest." not in host and not host.endswith(".ingest.sentry.io") and ".sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    # Capture DSN possibly broken by whitespace/newline within host
    # We'll first try to find the exact-looking DSN chunks and normalize inner whitespace.
    candidates = []
    for m in re.finditer(r"https?://\S+", text):
        candidates.append(m.group(0))
    # Also try spanning across whitespace until a whitespace after project id
    for m in re.finditer(r"https?://[^\s]+(?:\s+[^\s]+){0,2}", text):
        candidates.append(m.group(0))

    out = []
    seen = set()
    for c in candidates:
        # Remove embedded whitespace/newlines that might split host (as in provided text)
        norm = re.sub(r"\s+", "", c)
        if "@" in norm and "sentry" in norm.lower():
            if norm not in seen:
                seen.add(norm)
                out.append(norm)
    return out

def main():
    try:
        text = (
            "Service Configuration Manual\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: Sentry DSN\n"
            "Status Label: active\n"
            "Exact Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry\n"
            ".io/4510736758931456\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        findings = []

        dsns = extract_sentry_dsns(text)
        for dsn in dsns:
            findings.append(("sentry_dsn", dsn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")

    except Exception:
        # Must not crash; if anything unexpected happens, treat as invalid finding absence
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()