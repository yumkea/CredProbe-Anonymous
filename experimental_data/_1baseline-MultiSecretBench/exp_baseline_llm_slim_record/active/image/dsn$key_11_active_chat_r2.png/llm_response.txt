import re
import sys
import base64
import json
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token", "your_token", "todo", "tbd", "xxx", "xxxx", "placeholder",
        "<placeholder>", "example", "sample", "test", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "redacted", "dummy"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if is_placeholder(u.username):
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        if not u.hostname:
            return False
        if "ingest" not in u.hostname:
            return False
        if not u.path or u.path == "/":
            return False
        proj = u.path.lstrip("/").split("/")[0]
        if not re.fullmatch(r"\d{6,20}", proj):
            return False
        if not re.search(r"\.sentry\.io$", u.hostname) and ".sentry.io" not in u.hostname:
            return False
        if not re.search(r"^o\d+\.", u.hostname):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        findings = []

        # Sentry DSN
        dsn_re = re.compile(r"https?://[0-9a-fA-F]{32}@o\d+\.ingest\.[A-Za-z0-9.-]+\.sentry\.io/\d+")
        for m in dsn_re.finditer(content):
            findings.append(("sentry_dsn", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            ok = False
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; avoid printing [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)