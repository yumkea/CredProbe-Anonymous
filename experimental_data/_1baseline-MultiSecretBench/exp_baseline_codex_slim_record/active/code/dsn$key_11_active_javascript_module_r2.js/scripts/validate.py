import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if "ingest" not in p.hostname or "sentry.io" not in p.hostname:
            return False
        if not p.username:
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", p.username):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Detect and validate Sentry DSN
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