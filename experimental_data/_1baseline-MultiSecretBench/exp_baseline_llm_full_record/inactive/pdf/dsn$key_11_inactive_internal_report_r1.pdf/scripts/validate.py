import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "redacted", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "insert_", "insert-", "paste_"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or not u.path:
            return False

        # Require userinfo with key
        if "@" not in u.netloc:
            return False
        userinfo, hostport = u.netloc.rsplit("@", 1)
        if not userinfo or ":" in userinfo:
            # Sentry DSN key should be in username position (no password required)
            # Accept if only username present and non-empty
            return False

        key = userinfo
        if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", key):
            return False

        # Host should resemble sentry ingest host
        host = hostport.split(":", 1)[0].strip().lower()
        if not host:
            return False
        if "sentry.io" not in host:
            return False

        # Path contains project id as integer
        path = u.path.strip("/")
        if not path:
            return False
        if "/" in path:
            # Some DSNs might include extra segments; be conservative
            return False
        if not re.fullmatch(r"\d{3,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        indicators = []

        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        # Detect DSN-like string precisely (avoid broad false positives)
        if sentry_dsn.startswith("http") and "@o" in sentry_dsn and "sentry.io" in sentry_dsn:
            indicators.append(("sentry_dsn", sentry_dsn))

        if not indicators:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in indicators:
            if kind == "sentry_dsn":
                sys.stdout.write("[VALID]\n" if validate_sentry_dsn(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for safety
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()