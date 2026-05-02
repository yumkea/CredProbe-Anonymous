import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username or not re.fullmatch(r"[a-fA-F0-9]{8,64}", u.username):
            return False
        if not u.hostname:
            return False
        if "sentry" not in u.hostname.lower():
            return False
        m = re.fullmatch(r"/(\d+)", u.path or "")
        if not m:
            return False
        if int(m.group(1)) <= 0:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        if validate_sentry_dsn(dsn):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for line in findings:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)