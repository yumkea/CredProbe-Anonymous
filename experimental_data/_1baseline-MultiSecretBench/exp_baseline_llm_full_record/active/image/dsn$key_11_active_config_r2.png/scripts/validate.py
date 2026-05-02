import re
import sys
import base64
import json
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_token_here", "yourtoken", "todo", "tbd", "example", "test",
        "sample", "placeholder", "<placeholder>", "xxx", "xxxx", "null", "none",
        "password", "secret", "token", "apikey"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    dsn = dsn.strip().strip('"').strip("'")
    try:
        u = urlparse(dsn)
    except Exception:
        return False

    if u.scheme not in ("http", "https"):
        return False
    if not u.username:
        return False
    if u.password is not None:
        return False

    key = u.username
    if not re.fullmatch(r"[a-f0-9]{32}", key):
        return False

    host = (u.hostname or "").lower()
    if not host:
        return False
    if ".ingest." not in host or not host.endswith(".sentry.io"):
        return False

    path = (u.path or "").strip("/")
    if not re.fullmatch(r"\d{6,}", path):
        return False

    return True

def main():
    findings = []

    leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    if leaked_secret and leaked_secret.strip():
        findings.append(("sentry_dsn", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(val)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)