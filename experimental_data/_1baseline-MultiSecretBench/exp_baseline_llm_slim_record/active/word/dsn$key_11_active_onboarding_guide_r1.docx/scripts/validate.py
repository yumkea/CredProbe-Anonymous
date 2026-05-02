import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "<your", "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if "placeholder" in v or "your_" in v or "your-" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{32,64}", key):
            return False
        host = u.hostname
        if ".ingest." not in host or not host.endswith("sentry.io"):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        text = (
            "Environment Access Onboarding Guide\n"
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

        sentry_dsn_matches = re.findall(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/\d+", text)
        seen = set()
        for dsn in sentry_dsn_matches:
            if dsn in seen:
                continue
            seen.add(dsn)
            ok = validate_sentry_dsn(dsn)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)