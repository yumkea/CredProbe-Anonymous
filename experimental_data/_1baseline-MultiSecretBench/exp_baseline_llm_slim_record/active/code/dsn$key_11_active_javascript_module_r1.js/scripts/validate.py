import re
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder",
        "xxx", "xxxxxxxx", "redacted", "dummy"
    ]
    return any(p in v for p in placeholders) or v in {"", "null", "none", "undefined"}

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
            return False
        host = (u.hostname or "").strip()
        if not host:
            return False
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        if u.password not in (None, ""):
            return False
        if u.query or u.fragment:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []
    leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    findings.append(("sentry_dsn", leaked_secret))

    printed = 0
    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
            printed += 1
        except Exception:
            print("[INVALID]")
            printed += 1

    if printed == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")