import re
import sys
from urllib.parse import urlparse

DSN = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "REDACTED".lower()
    ]
    if v in placeholders:
        return True
    if "your_" in v or "insert_" in v:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    p = urlparse(dsn.strip())
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname:
        return False
    if "sentry.io" not in p.hostname:
        return False
    if not p.username:
        return False
    if not re.fullmatch(r"[0-9a-fA-F]{16,64}", p.username):
        return False
    path = (p.path or "").strip("/")
    if not path or not re.fullmatch(r"\d{6,20}", path):
        return False
    if not re.search(r"\bingest\b", p.hostname):
        return False
    return True

def main():
    try:
        found_any = False
        results = []

        if DSN and DSN.strip():
            found_any = True
            results.append("[VALID]" if validate_sentry_dsn(DSN) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(results) + "\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()