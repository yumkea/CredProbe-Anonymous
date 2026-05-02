import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        host = p.hostname.lower()
        if "sentry.io" not in host:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        if not re.fullmatch(r"[A-Za-z0-9]{20,}", p.username):
            return False
        return True
    except:
        return False

def main():
    findings = []

    leaked_secret_value = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
    findings.append(("sentry_dsn", leaked_secret_value))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except:
        print("[INVALID]")