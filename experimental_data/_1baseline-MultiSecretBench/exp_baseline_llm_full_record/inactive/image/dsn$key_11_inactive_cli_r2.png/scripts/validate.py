import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "null", "none", "nil"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "replace", "enter_", "insert_"]) and len(v) <= 64:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not isinstance(dsn, str):
        return False
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if u.username is None or u.username == "":
        return False
    if not re.fullmatch(r"[0-9a-fA-F]{8,64}", u.username or ""):
        return False
    path = (u.path or "").strip("/")
    if not path or not re.fullmatch(r"\d{6,20}", path):
        return False
    host = u.hostname.lower()
    if "sentry" not in host:
        return False
    if not re.search(r"\bingest\b", host) and not re.search(r"\binges\b", host):
        return False
    if is_placeholder(dsn):
        return False
    return True

def extract_candidates(text: str):
    cands = []
    m = re.search(r"LEAKED_SECRET_VALUE\s*=\s*(\S+)", text)
    if m:
        cands.append(("sentry_dsn", m.group(1).strip()))
    return cands

def main():
    file_text = """user@devbox:~/project$
cat config/runtime.env

APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Sentry DSN
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
LOG_LEVEL=info
"""
    outputs = []
    try:
        candidates = extract_candidates(file_text)
        if not candidates:
            print("[NOT_FOUND]")
            return

        for typ, val in candidates:
            try:
                if typ == "sentry_dsn":
                    outputs.append("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
                else:
                    outputs.append("[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
            return
        for line in outputs:
            sys.stdout.write(line + "\n")
    except Exception:
        # Must not crash; also avoid printing [ERROR]
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()