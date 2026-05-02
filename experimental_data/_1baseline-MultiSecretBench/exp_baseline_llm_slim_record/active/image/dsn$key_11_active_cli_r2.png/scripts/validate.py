import re
import sys
import base64
import json
from urllib.parse import urlparse

FILE_TEXT = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Sentry DSN
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
LOG_LEVEL=info
user@devbox:~/project$"""

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "todo", "tbd", "xxx", "xxxx", "your_", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy", "replace_me", "replace-me",
    ]
    if any(p in v for p in placeholders):
        return True
    if v in {"none", "null", "nil", "na", "n/a"}:
        return True
    return False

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
        key = u.username.strip()
        if not re.fullmatch(r"[a-f0-9]{32}", key):
            return False
        host = u.hostname
        # Typical Sentry DSN host patterns: o<org>.ingest(.<region>)?.sentry.io or sentry.io
        if "sentry.io" not in host:
            return False
        if not re.search(r"\bo\d+\b", host):
            return False
        path = (u.path or "").strip("/")
        if not path:
            return False
        if not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    dsns = []
    # Capture env-style assignment or any URL containing sentry.io with userinfo and numeric project id
    pat = re.compile(r"(https?://[^\s'\"`]+sentry\.io/[0-9]+)")
    for m in pat.finditer(text):
        dsns.append(m.group(1))
    return list(dict.fromkeys(dsns))

def main():
    try:
        findings = []

        dsns = extract_sentry_dsns(FILE_TEXT)
        for dsn in dsns:
            findings.append(("sentry_dsn", dsn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for the single attempted output context
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()