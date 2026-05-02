import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        key = p.username
        if not re.fullmatch(r"[a-fA-F0-9]{32}|[A-Za-z0-9]{32,64}", key):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    if leaked_secret:
        results.append("[VALID]" if is_valid_sentry_dsn(leaked_secret) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")