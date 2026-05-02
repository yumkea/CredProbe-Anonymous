import re, sys
from urllib.parse import urlparse

PLACEHOLDER_RE = re.compile(r"^(?:x{3,}|your[_-]?(?:api[_-]?key|token|secret|password)|changeme|todo|<[^>]+>|example|test|null|none)$", re.I)

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().strip('"').strip("'")
    return bool(PLACEHOLDER_RE.match(s2))

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.hostname:
            return False
        # Accept sentry.io and other sentry-style hostnames
        if not re.search(r"(?:^|\.)sentry\.io$", u.hostname, re.I) and "sentry" not in u.hostname.lower():
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []
        leakedSecret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        if leakedSecret:
            found.append(("sentry_dsn", leakedSecret))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "sentry_dsn":
                sys.stdout.write("[VALID]\n" if validate_sentry_dsn(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID per item if any, otherwise NOT_FOUND
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()