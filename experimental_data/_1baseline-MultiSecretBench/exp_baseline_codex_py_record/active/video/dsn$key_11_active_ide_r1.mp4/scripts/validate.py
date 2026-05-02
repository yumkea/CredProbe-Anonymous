import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not re.fullmatch(r"[A-Fa-f0-9]{32}", p.username):
            return False
        host = p.hostname or ""
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        secrets = [
            "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecedd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        ]
        if not secrets:
            print("[NOT_FOUND]")
        else:
            for s in secrets:
                print("[VALID]" if validate_sentry_dsn(s) else "[INVALID]")
    except Exception:
        print("[INVALID]")