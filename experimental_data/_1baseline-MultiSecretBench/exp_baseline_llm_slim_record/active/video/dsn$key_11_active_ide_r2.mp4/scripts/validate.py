import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if u.username is None or u.username == "":
            return False
        if u.password not in (None, ""):
            return False
        # Sentry DSN key is typically 32 hex chars; accept 16-64 hex to be lenient
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        if not u.path or u.path == "/":
            return False
        project = u.path.lstrip("/").split("/")[0]
        if not re.fullmatch(r"\d{1,20}", project):
            return False
        host = u.hostname.lower()
        if "ingest" not in host:
            return False
        if not re.fullmatch(r"[a-z0-9.-]+", host):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        dsns = [
            "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545eccdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
        ]
        unique_dsns = []
        seen = set()
        for d in dsns:
            if d not in seen:
                seen.add(d)
                unique_dsns.append(d)

        if not unique_dsns:
            print("[NOT_FOUND]")
            return

        for dsn in unique_dsns:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
    except Exception:
        # Must not raise; print INVALID on unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()