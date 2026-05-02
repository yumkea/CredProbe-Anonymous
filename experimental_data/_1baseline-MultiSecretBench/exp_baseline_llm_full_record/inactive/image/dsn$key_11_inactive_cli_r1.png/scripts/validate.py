import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_token_here", "yourtoken", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "test", "sample", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "placeholder", "example", "dummy"]):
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
        # key is typically 32 hex, but allow broader non-empty token
        if not re.fullmatch(r"[A-Za-z0-9]{16,64}", u.username):
            return False
        # host usually like o<digits>.ingest.sentry.io (or regional variants)
        host_ok = bool(re.search(r"\bsentry\.io\b", u.hostname))
        if not host_ok:
            return False
        m = re.fullmatch(r"/(\d+)", u.path or "")
        if not m:
            return False
        project_id = m.group(1)
        if len(project_id) < 3:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$
cat config/runtime.env

APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Sentry DSN
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
LOG_LEVEL=info
"""
        found = []

        # Extract Sentry DSN from env line
        m = re.search(r"(?m)^\s*LEAKED_SECRET_VALUE\s*=\s*(\S+)\s*$", content)
        if m:
            dsn = m.group(1).strip()
            found.append(("sentry_dsn", dsn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID per discovered item if any, else NOT_FOUND
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()