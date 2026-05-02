import re
import base64
import json
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "yourtoken",
    "todo", "example", "test", "xxx", "<placeholder>", "placeholder", "sample", "dummy"
}

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().strip('"').strip("'").lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    if "your_" in t or "your-" in t or "replace" in t:
        return True
    if re.fullmatch(r"x{3,}", t):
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
        if not u.hostname or "." not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    found = []

    # Sentry DSN
    for m in re.finditer(r'https?://[^\s"\'<>]+@[^/\s"\'<>]+/\d{3,}', text):
        found.append(("sentry_dsn", m.group(0)))

    # Generic secrets from KEY=VALUE patterns (conservative)
    for m in re.finditer(r'(?im)^\s*([A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|PASSPHRASE|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)\s*=\s*(.+?)\s*$', text):
        k = m.group(1)
        v = m.group(2).strip()
        if v and len(v) >= 1:
            if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                v = v[1:-1]
            found.append(("generic_kv", (k, v)))

    return found

def validate_generic_secret(k: str, v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    v_stripped = v.strip()
    if len(v_stripped) < 8:
        return False
    # Avoid marking obvious non-secret config values as secrets
    if k.upper() in {"APP_NAME", "FEATURE_CAPTURE", "REQUEST_TIMEOUT", "SECRET_TYPE", "SECRET_STATUS"}:
        return False
    # If value looks like a URL but isn't a known secret type, treat as invalid
    if re.match(r"^https?://", v_stripped, re.I):
        return False
    return True

def main():
    try:
        file_text = """APP_NAME=shadowforge
SECRET_TYPE="Sentry DSN"
SECRET_STATUS="inactive"
LEAKED_SECRET="https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        candidates = extract_candidates(file_text)

        results = []
        for kind, val in candidates:
            if kind == "sentry_dsn":
                results.append("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            elif kind == "generic_kv":
                k, v = val
                ok = validate_generic_secret(k, v)
                if ok:
                    results.append("[VALID]")
                else:
                    # only emit INVALID for generic_kv if it strongly looks like intended secret
                    if any(x in k.upper() for x in ("PASSWORD", "PASSWD", "PWD", "SECRET", "TOKEN", "PASSPHRASE", "CREDENTIAL", "API_KEY", "APIKEY")):
                        results.append("[INVALID]")

        # Deduplicate identical validations while preserving order
        out = []
        for r in results:
            if r not in out:
                out.append(r)

        if not out:
            print("[NOT_FOUND]")
        else:
            for line in out:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()