import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if ".ingest." not in p.hostname or "sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not re.fullmatch(r"\d+", path or ""):
            return False
        if len(p.username) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found_labels = []

        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        if validate_sentry_dsn(leaked_secret):
            found_labels.append("[VALID]")
        else:
            found_labels.append("[INVALID]")

        if not found_labels:
            print("[NOT_FOUND]")
        else:
            for lbl in found_labels:
                print(lbl)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()