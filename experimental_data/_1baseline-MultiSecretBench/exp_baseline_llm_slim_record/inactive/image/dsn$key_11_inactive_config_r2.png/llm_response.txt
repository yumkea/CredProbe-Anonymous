import re
import sys
import json
import base64
from urllib.parse import urlparse

FILE_TEXT = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Sentry DSN"
SECRET_STATUS="inactive"
LEAKED_SECRET="https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your_api_key_here", "todo", "tbd", "xxx", "xxxxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy", "none", "null"
    ]
    if v in placeholders:
        return True
    if v.startswith("your_") or v.endswith("_here"):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        p = urlparse(dsn.strip().strip('"').strip("'"))
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", p.username):
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").lstrip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def extract_quoted_env_value(key: str, text: str):
    m = re.search(r'(?m)^\s*' + re.escape(key) + r'\s*=\s*"([^"]*)"\s*$', text)
    if m:
        return m.group(1)
    m = re.search(r"(?m)^\s*" + re.escape(key) + r"\s*=\s*'([^']*)'\s*$", text)
    if m:
        return m.group(1)
    m = re.search(r'(?m)^\s*' + re.escape(key) + r'\s*=\s*([^\s#]+)\s*$', text)
    if m:
        return m.group(1)
    return None

def main():
    results = []

    dsn = extract_quoted_env_value("LEAKED_SECRET", FILE_TEXT)
    if dsn and "sentry" in (dsn.lower()):
        ok = validate_sentry_dsn(dsn)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)