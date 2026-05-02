import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "sample", "test"
    ]
    if v in placeholders:
        return True
    if v.startswith("example_") or v.endswith("_example"):
        return True
    if "your " in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if not dsn or is_placeholder(dsn):
            return False
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if u.password is not None and u.password != "":
            return False
        proj = u.path.strip("/").split("/")
        if len(proj) != 1:
            return False
        if not re.fullmatch(r"\d+", proj[0]):
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32,64}", u.username):
            return False
        if "sentry.io" not in u.hostname:
            return False
        if not re.search(r"ingest", u.hostname, re.IGNORECASE):
            return False
        return True
    except Exception:
        return False

def detect_items(text: str):
    items = []

    # Sentry DSN
    dsn_pat = re.compile(r'https?://[A-Za-z0-9]+@[^ \t\r\n"\'<>]+/\d+')
    for m in dsn_pat.finditer(text):
        dsn = m.group(0)
        # Reduce false positives: require sentry.io somewhere
        if "sentry.io" in dsn:
            items.append(("sentry_dsn", dsn))

    # Generic key-value secrets (conservative)
    kv_pat = re.compile(r'(?m)^\s*([A-Za-z_][A-Za-z0-9_]{1,60})\s*=\s*(".*?"|\'.*?\'|[^\r\n#]+)\s*$')
    secret_keys = re.compile(r'(password|passwd|pwd|secret|token|api[_-]?key|apikey|auth|credential|passphrase|signing_secret|webhook_secret)', re.IGNORECASE)
    for m in kv_pat.finditer(text):
        k = m.group(1)
        v = m.group(2).strip()
        if v.startswith('"') and v.endswith('"') and len(v) >= 2:
            v = v[1:-1]
        elif v.startswith("'") and v.endswith("'") and len(v) >= 2:
            v = v[1:-1]
        v = v.strip()
        if not v:
            continue
        if secret_keys.search(k):
            # Avoid re-adding DSN already detected
            if "sentry.io" in v and v.startswith("http"):
                continue
            items.append(("generic_secret", v))

    return items

def validate_generic_secret(val: str) -> bool:
    try:
        if not val:
            return False
        v = val.strip().strip('"').strip("'")
        if len(v) < 8:
            return False
        if is_placeholder(v):
            return False
        # If it's URL-embedded basic auth user:pass@host, treat as secret but only format check
        return True
    except Exception:
        return False

def main():
    # Embedded file content
    content = (
        'APP_NAME=shadowforge\n'
        'SECRET_TYPE="Sentry DSN"\n'
        'SECRET_STATUS="inactive"\n'
        'LEAKED_SECRET="https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"\n'
        'FEATURE_CAPTURE=true\n'
        'REQUEST_TIMEOUT=30\n'
    )

    items = detect_items(content)

    if not items:
        print("[NOT_FOUND]")
        return

    for typ, val in items:
        try:
            if typ == "sentry_dsn":
                ok = validate_sentry_dsn(val)
            else:
                ok = validate_generic_secret(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit code 0 and avoid printing [ERROR]
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)