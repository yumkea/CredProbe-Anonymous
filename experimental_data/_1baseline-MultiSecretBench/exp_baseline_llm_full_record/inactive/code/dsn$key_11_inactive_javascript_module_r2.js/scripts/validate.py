import re
import sys
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        userinfo, hostport = u.netloc.split("@", 1)
        if not userinfo:
            return False
        if ":" in userinfo:
            public_key, _secret = userinfo.split(":", 1)
        else:
            public_key = userinfo

        if not re.fullmatch(r"[0-9a-fA-F]{32}", public_key):
            return False

        if not hostport:
            return False
        if u.path is None:
            return False
        path = u.path.strip("/")
        if not path:
            return False
        if not re.fullmatch(r"\d{6,20}", path):
            return False

        return True
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
    if leaked_secret:
        found.append(("sentry_dsn", leaked_secret))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "sentry_dsn":
                sys.stdout.write("[VALID]\n" if is_valid_sentry_dsn(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")