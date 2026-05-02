import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        p = urlparse(dsn)
        if p.scheme != "https":
            return False
        if not p.username or not re.fullmatch(r"[0-9a-fA-F]{32}", p.username):
            return False
        if not p.hostname or "ingest" not in p.hostname or "sentry" not in p.hostname:
            return False
        if not p.path or not re.fullmatch(r"/\d+", p.path):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        if is_valid_sentry_dsn(dsn):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)