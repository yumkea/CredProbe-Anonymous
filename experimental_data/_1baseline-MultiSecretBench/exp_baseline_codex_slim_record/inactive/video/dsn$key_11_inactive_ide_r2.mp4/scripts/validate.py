import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if ".sentry.io" not in p.hostname:
            return False
        project = p.path.strip("/")
        if not project.isdigit():
            return False
        if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", p.username):
            return False
        return True
    except Exception:
        return False

def main():
    findings = [
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
    ]

    unique_findings = []
    seen = set()
    for f in findings:
        if f not in seen:
            seen.add(f)
            unique_findings.append(f)

    if not unique_findings:
        print("[NOT_FOUND]")
        return

    for dsn in unique_findings:
        try:
            if validate_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")