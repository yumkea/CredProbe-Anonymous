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
        if "." not in host:
            return False
        project = p.path.strip("/")
        if not project or not re.fullmatch(r"\d+", project):
            return False
        if "sentry.io" not in host:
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
        findings = []
        m = re.search(r"LEAKED_SECRET_VALUE\s*=\s*(https?://\S+)", content)
        if m:
            findings.append(("sentry_dsn", m.group(1).strip()))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "sentry_dsn":
                print("[VALID]" if is_valid_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()