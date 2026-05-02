import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", p.username):
            return False
        if not p.hostname:
            return False
        if ".sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    findings.append(validate_sentry_dsn(dsn))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")