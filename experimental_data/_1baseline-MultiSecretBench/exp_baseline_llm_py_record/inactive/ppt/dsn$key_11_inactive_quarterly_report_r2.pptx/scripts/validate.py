import re
import sys
import json
import base64
from urllib.parse import urlparse

FILE_TEXT = """Quarterly Report
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "todo", "placeholder",
        "<placeholder>", "example", "test", "sample", "null", "none", "n/a"
    ]
    return any(p in v for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username or ""):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host and "sentry" not in host:
            return False
        if "ingest" not in host:
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    dsns = []
    for m in re.finditer(r"https?://[^\s\"'<>]+", text):
        url = m.group(0).rstrip(").,;")
        if "sentry" in url.lower() and "@" in url and "/"+"" in url:
            dsns.append(url)
    seen = set()
    out = []
    for d in dsns:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out

def main():
    try:
        findings = []
        dsns = extract_sentry_dsns(FILE_TEXT)
        for dsn in dsns:
            findings.append(("sentry_dsn", dsn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()