import base64
import re
import sys
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
    "yourpassword", "your_password", "password", "pass", "secret", "token", "apikey",
    "example", "test", "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "null", "none"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if "your_" in low or "your-" in low:
        return True
    if low.startswith("<") and low.endswith(">"):
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    u = (url or "").strip().strip('"').strip("'")
    if not u:
        return False
    try:
        p = urlparse(u)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        user = p.username
        pw = p.password
        if not user or not pw:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False
        if len(user) < 1 or len(pw) < 4:
            return False
        # Ensure user:pass is representable in Basic auth header (latin-1 per RFC 7617)
        try:
            up = f"{user}:{pw}".encode("latin-1", errors="strict")
        except Exception:
            return False
        _ = base64.b64encode(up).decode("ascii")
        return True
    except Exception:
        return False

def main():
    found_any = False
    results = []

    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect & validate HTTP Basic Auth URL (user:pass@host)
    if re.search(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s]+", leaked_secret.strip()):
        found_any = True
        try:
            ok = validate_basic_auth_url(leaked_secret)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for any attempted validation
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)