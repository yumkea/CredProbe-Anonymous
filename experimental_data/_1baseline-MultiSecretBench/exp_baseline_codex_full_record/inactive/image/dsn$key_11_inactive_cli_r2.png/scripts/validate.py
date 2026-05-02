import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        host = p.hostname.lower()
        if "sentry.io" not in host:
            return False
        if "/ingest" not in p.path and ".ingest." not in host:
            return False
        project = p.path.strip("/").split("/")[-1] if p.path.strip("/") else ""
        if not project.isdigit():
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """user@devbox:~/project$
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

        m = re.search(r"LEAKED_SECRET_VALUE=(https?://[^\s]+)", text)
        if m:
            findings.append(("sentry_dsn", m.group(1).strip()))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "sentry_dsn":
                    print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")