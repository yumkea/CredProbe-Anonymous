import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "placeholder", "sample"
    }
    return s in placeholders or s == ""

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip().strip('"').strip("'")
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        key, host = p.netloc.split("@", 1)
        if not key or len(key) < 16:
            return False
        if "ingest" not in host or "sentry.io" not in host:
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Sentry DSN"
SECRET_STATUS="active"
LEAKED_SECRET="https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        results = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            secret_val = m.group(1)
            if is_placeholder(secret_val):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_sentry_dsn(secret_val) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()