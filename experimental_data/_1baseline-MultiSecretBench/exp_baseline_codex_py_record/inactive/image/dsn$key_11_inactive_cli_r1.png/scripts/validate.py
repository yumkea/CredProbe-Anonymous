import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        host = p.hostname
        if "sentry.io" not in host:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        if len(path) < 6:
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

        m = re.search(r'LEAKED_SECRET_VALUE=(https?://[^\s]+)', content)
        if m:
            found.append(("sentry_dsn", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, value in found:
            if typ == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()