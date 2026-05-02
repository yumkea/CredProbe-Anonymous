import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or not p.path:
            return False
        if "@" not in p.netloc:
            return False
        auth, host = p.netloc.split("@", 1)
        if not auth or not host:
            return False
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", auth):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Sentry DSN"
SECRET_STATUS="active"
LEAKED_SECRET="https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(("sentry_dsn", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "sentry_dsn":
                print("[VALID]" if is_valid_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()