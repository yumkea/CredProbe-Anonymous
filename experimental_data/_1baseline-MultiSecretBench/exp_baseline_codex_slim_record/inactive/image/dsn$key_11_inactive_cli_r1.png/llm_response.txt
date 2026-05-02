import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or len(userinfo) < 8:
            return False
        if not host:
            return False
        if not p.path or p.path == "/":
            return False
        project = p.path.strip("/").split("/")[-1]
        if not re.fullmatch(r"\d+", project):
            return False
        if "sentry.io" not in host and "sentry." not in host:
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

        dsn_matches = re.findall(r'https?://[^\s"\']+', content)
        for m in dsn_matches:
            if "sentry" in m.lower():
                found.append(("sentry_dsn", m))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "sentry_dsn":
                print("[VALID]" if is_valid_sentry_dsn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()