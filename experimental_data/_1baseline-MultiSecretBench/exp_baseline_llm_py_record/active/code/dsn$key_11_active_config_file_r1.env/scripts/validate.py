import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "sample",
        "replace_me", "replace-me", "insert_here", "insert-here", "null", "none"
    ]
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
    try:
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in u.hostname.lower():
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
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
        found_any = False
        results = []

        dsn_match = re.search(r'LEAKED_SECRET\s*=\s*"(https?://[^"\s]+)"', content)
        if dsn_match:
            found_any = True
            dsn = dsn_match.group(1)
            results.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)

        return 0
    except Exception:
        print("[INVALID]")
        return 0

if __name__ == "__main__":
    sys.exit(main())