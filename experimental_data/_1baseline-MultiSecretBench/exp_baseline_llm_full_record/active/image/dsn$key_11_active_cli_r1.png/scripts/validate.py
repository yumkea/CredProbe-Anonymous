import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "replace_me", "replace-this", "dummy"
    ]
    if low in placeholders:
        return True
    if any(p in low for p in ["your_", "replace", "placeholder", "dummy"]) and len(v) <= 64:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username or ""):
            return False
        if not u.hostname:
            return False
        if "ingest.sentry.io" not in (u.hostname or ""):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        if not re.search(r"^o\d+\.", u.hostname or ""):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    # Sentry DSN pattern: https://<32hex>@o<digits>.ingest.<region>.sentry.io/<projectid>
    pat = re.compile(r"https?://[0-9a-fA-F]{32}@o\d+\.ingest\.[A-Za-z0-9.-]*sentry\.io/\d+")
    return list(dict.fromkeys(pat.findall(text)))

def main():
    content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Sentry DSN
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
LOG_LEVEL=info
user@devbox:~/project$
"""
    results = []
    try:
        dsns = extract_sentry_dsns(content)
        for dsn in dsns:
            ok = validate_sentry_dsn(dsn)
            results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if something goes wrong, treat as invalid detection if any were attempted,
        # otherwise report NOT_FOUND.
        results = []

    if results:
        sys.stdout.write("\n".join(results) + "\n")
    else:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0; do not output [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)