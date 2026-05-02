import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if ".ingest." not in p.hostname or "sentry" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        if len(path) < 6:
            return False
        key = p.username
        if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        findings.append("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")

        if findings:
            for f in findings:
                print(f)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")