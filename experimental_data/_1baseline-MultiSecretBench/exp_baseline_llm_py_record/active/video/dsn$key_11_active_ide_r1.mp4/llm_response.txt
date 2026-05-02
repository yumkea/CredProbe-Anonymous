import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if not isinstance(dsn, str) or not dsn:
            return False
        dsn = dsn.strip()

        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[A-Fa-f0-9]{32,64}", u.username):
            return False
        host = u.hostname or ""
        if "ingest." not in host or "sentry" not in host:
            return False
        path = (u.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    secrets = [
        "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecedd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
    ]

    found_any = False
    seen = set()
    for s in secrets:
        if s in seen:
            continue
        seen.add(s)
        if not s:
            continue
        found_any = True
        try:
            ok = validate_sentry_dsn(s)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")