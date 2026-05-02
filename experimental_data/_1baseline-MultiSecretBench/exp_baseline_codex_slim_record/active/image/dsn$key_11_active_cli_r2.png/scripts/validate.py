import re
from urllib.parse import urlparse

def is_sentry_dsn_valid(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if "ingest" not in p.hostname or "sentry.io" not in p.hostname:
            return False
        if not p.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", p.username):
            return False
        path = (p.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Sentry DSN
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
LOG_LEVEL=info
user@devbox:~/project$"""
        found = False

        m = re.search(r"LEAKED_SECRET_VALUE=(https?://[^\s]+)", text)
        if m:
            found = True
            dsn = m.group(1)
            print("[VALID]" if is_sentry_dsn_valid(dsn) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()