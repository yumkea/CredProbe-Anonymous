import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme != "https":
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        auth, host = u.netloc.split("@", 1)
        if not auth or not re.fullmatch(r"[A-Fa-f0-9]{32}", auth):
            return False
        if "ingest" not in host or "sentry.io" not in host:
            return False
        path = u.path.strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        found_any = True
        if found_any:
            print("[VALID]" if is_valid_sentry_dsn(leaked_secret) else "[INVALID]")
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()