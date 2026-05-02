import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    p = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "your_api_key_here", "dummy", "sample"
    }
    return p in placeholders or p == ""

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.hostname:
            return False
        if "ingest" not in u.hostname or "sentry.io" not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not path.isdigit():
            return False
        if len(u.username) < 16:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Sentry DSN
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
LOG_LEVEL=info
user@devbox:~/project$"""
        findings = []

        m = re.search(r"LEAKED_SECRET_VALUE=(https?://[^\s]+)", content)
        if m:
            findings.append(("sentry_dsn", m.group(1).strip()))

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            if t == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()