import re
import sys
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
    "password", "pass", "admin", "root", "null", "none"
}

def safe_b64decode(s: str) -> bool:
    try:
        pad = (-len(s)) % 4
        ss = s + ("=" * pad)
        base64.b64decode(ss.encode("ascii"), validate=True)
        return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "replace_me", "insert_", "enter_", "sample_", "dummy"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        return True
    except Exception:
        return False

def detect_and_validate(text: str):
    findings = []

    m = re.search(r'LEAKED_SECRET\s*=\s*"(http[s]?://[^"]+)"', text)
    if m:
        url = m.group(1)
        findings.append(("basic_auth_url", url, validate_basic_auth_url(url)))

    m2 = re.search(r'Authorization:\s*Basic\s+([A-Za-z0-9+/=]+)', text, re.IGNORECASE)
    if m2:
        b64 = m2.group(1)
        ok = safe_b64decode(b64)
        if ok:
            try:
                raw = base64.b64decode(b64 + ("=" * ((-len(b64)) % 4))).decode("utf-8", "ignore")
                ok = ":" in raw and len(raw.split(":", 1)[0]) > 0 and len(raw.split(":", 1)[1]) > 0
                if ok:
                    u, pw = raw.split(":", 1)
                    if is_placeholder(u) or is_placeholder(pw):
                        ok = False
            except Exception:
                ok = False
        findings.append(("basic_auth_header", b64, ok))

    return findings

def main():
    file_text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="HTTP Basic Auth URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="http://testuser:TestPass124!@219.223.206.186:11451"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
    try:
        findings = detect_and_validate(file_text)
        if not findings:
            print("[NOT_FOUND]")
            return
        for _, _, ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()