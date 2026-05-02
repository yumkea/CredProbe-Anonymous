import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = re.sub(r"\s+", "", dsn.strip())
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry" not in p.hostname.lower():
            return False
        if not p.path or p.path == "/":
            return False
        project_id = p.path.strip("/").split("/")[-1]
        if not re.fullmatch(r"\d+", project_id):
            return False
        return True
    except Exception:
        return False

def main():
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

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")