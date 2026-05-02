import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn):
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if ".ingest." not in p.hostname or "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        if len(p.username) < 16 or not re.fullmatch(r"[a-fA-F0-9]+", p.username):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    outputs = []
    try:
        sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        outputs.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)