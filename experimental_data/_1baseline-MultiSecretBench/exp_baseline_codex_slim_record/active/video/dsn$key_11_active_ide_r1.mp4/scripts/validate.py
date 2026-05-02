import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme != "https":
            return False
        if not p.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", p.username):
            return False
        host = p.hostname or ""
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        dsns = [
            "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecedd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        ]
        found = False
        for d in dsns:
            found = True
            if validate_sentry_dsn(d):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()