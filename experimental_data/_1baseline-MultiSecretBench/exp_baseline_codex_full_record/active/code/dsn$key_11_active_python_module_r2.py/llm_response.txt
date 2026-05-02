import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme != "https":
            return False
        if not p.username or len(p.username) < 16:
            return False
        if not p.hostname:
            return False
        host = p.hostname
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        if not p.path or p.path == "/":
            return False
        project_id = p.path.strip("/")
        if not re.fullmatch(r"\d+", project_id):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        findings = []

        if leaked_secret:
            findings.append(("sentry_dsn", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "sentry_dsn":
                print("[VALID]" if is_valid_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()