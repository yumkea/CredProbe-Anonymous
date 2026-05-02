import re
import sys
from urllib.parse import urlparse

def is_sentry_dsn_valid(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if u.password:
            return False
        if not u.hostname:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        if "/".join([p for p in u.path.split("/") if p]) == "":
            return False
        project = u.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d+", project):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Extracted from provided file content (hardcoded)
    sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    # Validate Sentry DSN (format validation)
    found_any = True
    outputs.append("[VALID]" if is_sentry_dsn_valid(sentry_dsn) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid if anything unexpected occurs.
        print("[INVALID]")
        sys.exit(0)