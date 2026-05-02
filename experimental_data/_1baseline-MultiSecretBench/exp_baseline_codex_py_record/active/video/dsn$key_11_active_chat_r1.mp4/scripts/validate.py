import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn):
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        host = p.hostname.lower()
        if "sentry.io" not in host:
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        if len(p.username) < 16:
            return False
        return True
    except Exception:
        return False

def main():
    findings = [
        "https://2f0d5790009a48d545ecdd4f74fb197b0e451073675231320.inspect.centrin/451073675893",
        "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
    ]

    if not findings:
        print("[NOT_FOUND]")
        return

    for item in findings:
        try:
            if validate_sentry_dsn(item):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")