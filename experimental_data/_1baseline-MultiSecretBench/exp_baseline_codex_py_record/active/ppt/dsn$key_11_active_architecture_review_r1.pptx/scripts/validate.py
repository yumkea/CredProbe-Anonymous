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
        if "ingest." not in p.hostname or "sentry.io" not in p.hostname:
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", p.username):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        findings.append(validate_sentry_dsn(dsn))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")