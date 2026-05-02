import re
import sys
import json
import base64
from urllib.parse import urlparse

LEAKED_SECRET = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        if not u.hostname:
            return False
        if not u.path or u.path == "/":
            return False
        project_id = u.path.lstrip("/").split("/")[0]
        if not re.fullmatch(r"\d{6,}", project_id):
            return False

        userinfo = u.netloc.split("@", 1)[0]
        key = userinfo.split(":", 1)[0]
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", key):
            return False

        if "sentry.io" not in u.hostname.lower():
            return False

        return True
    except Exception:
        return False

def main() -> None:
    try:
        found = []

        if "sentry.io" in LEAKED_SECRET:
            found.append(("sentry_dsn", LEAKED_SECRET))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, val in found:
            ok = validate_sentry_dsn(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()