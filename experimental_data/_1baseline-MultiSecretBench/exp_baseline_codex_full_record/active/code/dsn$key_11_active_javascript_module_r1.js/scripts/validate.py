import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme != "https":
            return False
        if not p.netloc or not p.path:
            return False
        if "@" not in p.netloc:
            return False
        public_key, host = p.netloc.split("@", 1)
        if not re.fullmatch(r"[a-fA-F0-9]{32}", public_key):
            return False
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        project = p.path.strip("/")
        if not re.fullmatch(r"\d+", project):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        results.append("[VALID]" if is_valid_sentry_dsn(leaked_secret) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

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