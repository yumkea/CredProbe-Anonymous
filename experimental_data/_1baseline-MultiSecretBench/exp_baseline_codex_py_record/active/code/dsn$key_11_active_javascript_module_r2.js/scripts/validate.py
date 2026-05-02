import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or not p.path:
            return False
        if "@" not in p.netloc:
            return False
        key, host = p.netloc.split("@", 1)
        if not re.fullmatch(r"[A-Fa-f0-9]{32}", key):
            return False
        if "ingest" not in host or "sentry.io" not in host:
            return False
        project = p.path.strip("/")
        if not re.fullmatch(r"\d+", project):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = [
            ("sentry_dsn", "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456")
        ]

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()