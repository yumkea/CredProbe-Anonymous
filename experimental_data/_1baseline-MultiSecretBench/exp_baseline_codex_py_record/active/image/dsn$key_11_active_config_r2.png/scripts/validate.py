import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or not re.fullmatch(r"[a-fA-F0-9]{32}", userinfo):
            return False
        if "ingest" not in host or "sentry.io" not in host:
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        found = False

        if leaked_secret:
            found = True
            if is_valid_sentry_dsn(leaked_secret):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")