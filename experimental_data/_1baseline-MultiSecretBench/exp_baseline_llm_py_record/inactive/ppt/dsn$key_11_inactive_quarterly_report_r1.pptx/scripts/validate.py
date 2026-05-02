import re
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "dummy", "fake"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        host = u.hostname or ""
        if "sentry" not in host.lower():
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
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
        findings = []

        dsn_pattern = re.compile(r"https?://[^\s'\"<>]+@[^/\s'\"<>]+/\d+")
        for m in dsn_pattern.finditer(text):
            dsn = m.group(0).strip().rstrip(").,;")
            if validate_sentry_dsn(dsn):
                findings.append("[VALID]")
            else:
                findings.append("[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for line in findings:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()