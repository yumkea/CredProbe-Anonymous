import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[a-f0-9]{32}", key):
            return False
        if not u.hostname:
            return False
        if "ingest.sentry.io" not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{4,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        findings.append(("sentry_dsn", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()