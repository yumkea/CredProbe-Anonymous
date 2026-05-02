import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.hostname:
            return False
        if ".ingest." not in p.hostname or "sentry.io" not in p.hostname:
            return False
        if not p.username or not re.fullmatch(r"[a-fA-F0-9]{32}", p.username):
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []

        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        findings.append(("sentry_dsn", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "sentry_dsn":
                    print("[VALID]" if is_valid_sentry_dsn(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")