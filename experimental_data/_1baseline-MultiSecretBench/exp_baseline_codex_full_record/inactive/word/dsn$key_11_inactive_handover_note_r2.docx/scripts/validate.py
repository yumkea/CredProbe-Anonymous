import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or len(userinfo) < 8:
            return False
        if not host:
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        if "sentry.io" not in host:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        if re.search(r"^https?://[^@\s]+@[^/\s]+/\d+$", sentry_dsn):
            findings.append(("sentry_dsn", sentry_dsn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "sentry_dsn":
                print("[VALID]" if is_valid_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()