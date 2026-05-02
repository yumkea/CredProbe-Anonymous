import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "dummy"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-f0-9]{32}", u.username):
            return False
        host = u.hostname or ""
        if ".ingest." not in host and not host.endswith(".ingest.sentry.io") and "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        if not re.fullmatch(r"o\d+\.ingest(\.[a-z0-9-]+)?\.sentry\.io", host):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    dsns = []
    for m in re.finditer(r"https?://[^\s'\"<>]+", text):
        url = m.group(0).strip().rstrip(").,;")
        if "sentry.io/" in url and "@o" in url and "/ingest" in url:
            dsns.append(url)
    return dsns

def main():
    try:
        file_text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration:
https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        findings = []

        dsns = extract_sentry_dsns(file_text)
        for dsn in dsns:
            if is_placeholder(dsn):
                findings.append(False)
            else:
                findings.append(validate_sentry_dsn(dsn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected runtime issue
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()