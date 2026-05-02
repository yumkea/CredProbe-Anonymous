import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "your-token-here", "your_token_here", "yourpassword", "your_password",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in u.hostname:
            return False
        if not u.path or u.path == "/":
            return False
        proj = u.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d{6,20}", proj):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found_any = False
        outputs = []

        # Embedded extracted value from provided file content
        sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

        # Detect Sentry DSN (only if it matches strong DSN pattern)
        if re.search(r"https?://[0-9a-fA-F]{32}@[^/\s]+/\d+", sentry_dsn):
            found_any = True
            try:
                outputs.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            sys.stdout.write(line + "\n")
    except Exception:
        # Must not crash; keep exit code 0; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()