import re
import sys
import json
import base64
from urllib.parse import urlparse

TEXT = """Quarterly Report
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

PLACEHOLDERS = {
    "changeme", "change_me", "replace_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "sample", "dummy",
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "replace", "changeme", "todo", "placeholder", "example"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if is_placeholder(dsn):
            return False
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        if not re.search(r"^o\d+\.", host):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{3,20}", path):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    dsns = []
    pattern = re.compile(r"https?://[^\s\"'<>]+sentry\.io/[0-9]+", re.IGNORECASE)
    for m in pattern.finditer(text):
        dsns.append(m.group(0))
    return list(dict.fromkeys(dsns))

def main():
    try:
        found = []
        dsns = extract_sentry_dsns(TEXT)
        for dsn in dsns:
            found.append(("sentry_dsn", dsn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()