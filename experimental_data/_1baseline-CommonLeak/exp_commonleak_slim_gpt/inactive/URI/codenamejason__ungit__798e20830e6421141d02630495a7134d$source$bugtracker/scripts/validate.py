import re
import sys
import json
import base64
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        userinfo, hostport = u.netloc.split("@", 1)
        if not userinfo:
            return False
        if ":" in userinfo:
            public_key = userinfo.split(":", 1)[0]
        else:
            public_key = userinfo
        if not re.fullmatch(r"[a-fA-F0-9]{32,}", public_key):
            return False
        if not hostport:
            return False
        path = u.path.strip("/")
        if not path:
            return False
        parts = path.split("/")
        project = parts[-1]
        if not project.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        # Embedded extracted value(s) from file
        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455/12434"

        # Detect Sentry DSN
        if re.search(r"https?://[^@\s]+@[^/\s]+/\d+", sentry_dsn):
            found.append(("sentry_dsn", sentry_dsn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            ok = False
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()