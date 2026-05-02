import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_token_here", "todo", "tbd", "xxx", "example", "test", "<placeholder>",
        "placeholder", "null", "none", "undefined"
    ]
    return any(p in v for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-f0-9]{32}", u.username):
            return False
        host = u.hostname or ""
        if "ingest.sentry.io" not in host:
            return False
        path = (u.path or "").lstrip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content (hardcoded, no I/O)
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    if sentry_dsn:
        findings.append(("sentry_dsn", sentry_dsn))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")