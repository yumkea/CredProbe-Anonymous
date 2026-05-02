import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "your token here", "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder",
        "example", "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key", "your token", "insert_key", "replace_me"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or "ingest" not in u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        if not u.path:
            return False
        project = u.path.strip("/").split("/")[0] if u.path.strip("/") else ""
        if not re.fullmatch(r"\d{6,20}", project):
            return False
        if not re.search(r"(?:^|\.)(sentry\.io)$", u.hostname) and "sentry.io" not in u.hostname:
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    found = []

    # Sentry DSN
    for m in re.finditer(r"https?://[0-9a-fA-F]{32}@[^ \t\r\n]+/[\d]{6,20}", text):
        found.append(("sentry_dsn", m.group(0)))

    return found

def main():
    text = (
        "Project Handover Note\n"
        "Context\n"
        "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
        "Credential Snapshot\n"
        "Secret Type: Sentry DSN\n"
        "Status Label: active\n"
        "Exact Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456\n"
        "Handling Notes\n"
        "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
        "Operational Notes\n"
        "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
    )

    candidates = extract_candidates(text)
    if not candidates:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    outputs = []
    for kind, val in candidates:
        try:
            if kind == "sentry_dsn":
                outputs.append("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; report INVALID for an unexpected failure.
        sys.stdout.write("[INVALID]\n")