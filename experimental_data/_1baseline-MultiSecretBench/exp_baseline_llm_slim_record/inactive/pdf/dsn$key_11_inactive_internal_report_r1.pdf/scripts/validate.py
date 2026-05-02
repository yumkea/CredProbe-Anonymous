import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.hostname:
            return False
        if not u.path or u.path == "/":
            return False
        project_id = u.path.lstrip("/").split("/")[0]
        if not re.fullmatch(r"\d{6,}", project_id or ""):
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
            return False
        if "sentry.io" not in (u.hostname or ""):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found_any = False
        outputs = []

        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        if sentry_dsn:
            found_any = True
            outputs.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()