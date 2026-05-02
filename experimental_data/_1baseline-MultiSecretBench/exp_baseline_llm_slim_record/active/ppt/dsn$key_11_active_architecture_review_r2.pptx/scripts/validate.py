import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username or not re.fullmatch(r"[0-9a-fA-F]{32,64}", u.username):
            return False
        if not u.hostname:
            return False
        if "ingest.sentry.io" not in u.hostname:
            return False
        m = re.fullmatch(r"/(\d+)", u.path or "")
        if not m:
            return False
        project_id = m.group(1)
        if not (1 <= len(project_id) <= 20):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    found.append(("sentry_dsn", sentry_dsn))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")