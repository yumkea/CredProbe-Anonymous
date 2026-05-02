import re
import sys
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip().strip('"').strip("'")
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.username:
            return False
        if not p.path:
            return False
        project_id = p.path.lstrip("/").split("/")[0]
        if not re.fullmatch(r"\d+", project_id or ""):
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", p.username or ""):
            return False
        if "sentry.io" not in (p.hostname or ""):
            return False
        return True
    except Exception:
        return False

def main() -> None:
    secrets = [
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
    ]

    found_any = False
    for dsn in secrets:
        if dsn and isinstance(dsn, str) and dsn.strip():
            found_any = True
            try:
                if is_valid_sentry_dsn(dsn):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)