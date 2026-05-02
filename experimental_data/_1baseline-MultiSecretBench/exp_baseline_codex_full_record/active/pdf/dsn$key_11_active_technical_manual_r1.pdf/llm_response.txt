import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    if not dsn or " " in dsn:
        return False
    p = urlparse(dsn)
    if p.scheme not in ("http", "https"):
        return False
    if not p.username:
        return False
    if not p.hostname:
        return False
    if "ingest" not in p.hostname or "sentry" not in p.hostname:
        return False
    if not p.path or not re.fullmatch(r"/\d+", p.path):
        return False
    if not re.fullmatch(r"[0-9a-fA-F]{32}", p.username):
        return False
    return True

def main():
    try:
        findings = []
        dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        findings.append(is_valid_sentry_dsn(dsn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()