import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not re.fullmatch(r"[0-9a-fA-F]{32}", p.username):
            return False
        if not p.hostname:
            return False
        if ".ingest." not in p.hostname or "sentry.io" not in p.hostname:
            return False
        host_prefix = p.hostname.split(".ingest.")[0]
        if not host_prefix.isdigit():
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        dsns = [
            "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545eccdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        ]
        if not dsns:
            print("[NOT_FOUND]")
        else:
            for d in dsns:
                print("[VALID]" if is_valid_sentry_dsn(d) else "[INVALID]")
    except Exception:
        print("[INVALID]")