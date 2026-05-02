import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not p.hostname or not p.path:
            return False
        host = p.hostname
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        project_id = p.path.strip("/")
        if not project_id.isdigit():
            return False
        key = p.username
        if not re.fullmatch(r"[A-Fa-f0-9]{32}", key):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("sentry_dsn", "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "sentry_dsn":
                    print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")