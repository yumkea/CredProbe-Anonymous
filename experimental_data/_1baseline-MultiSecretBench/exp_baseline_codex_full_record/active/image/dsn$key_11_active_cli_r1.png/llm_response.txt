import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "undefined"
    }
    return s in placeholders or s == ""

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if is_placeholder(dsn):
            return False
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "ingest" not in p.hostname or "sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        if len(p.username) < 16:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        leaked_secret_type = "Sentry DSN"
        leaked_secret_value = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

        found = False

        if leaked_secret_type.lower() == "sentry dsn" and leaked_secret_value:
            found = True
            if validate_sentry_dsn(leaked_secret_value):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
            return

        for r in results:
            print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()