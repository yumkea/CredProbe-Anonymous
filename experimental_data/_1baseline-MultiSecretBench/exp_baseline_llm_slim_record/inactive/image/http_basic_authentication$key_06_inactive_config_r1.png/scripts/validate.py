import re
import sys
from urllib.parse import urlsplit

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "example", "test", "xxx", "xxxxxxxx", "<placeholder>", "placeholder", "password"
}

def is_placeholder(s: str) -> bool:
    x = s.strip().strip('"').strip("'").lower()
    if x in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x+", x or ""):
        return True
    if "your_" in x and ("key" in x or "token" in x or "secret" in x or "password" in x):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https"):
            return False
        if not parts.hostname:
            return False
        if parts.username is None or parts.password is None:
            return False
        if len(parts.username) < 1 or len(parts.password) < 1:
            return False
        if is_placeholder(parts.username) or is_placeholder(parts.password):
            return False
        if parts.port is None:
            return False
        if not (1 <= int(parts.port) <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

        # Detect/validate Basic Auth embedded in URL (user:pass@host)
        if re.search(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s]+$', leaked_secret.strip()):
            parts = urlsplit(leaked_secret.strip())
            if parts.username is not None and parts.password is not None:
                found.append(("basic_auth_url", leaked_secret))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "basic_auth_url":
                    ok = validate_basic_auth_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected failure
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()