import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        host = p.hostname
        if ".sentry.io" not in host and ".ingest.sentry.io" not in host and ".inges.us.sentry.io" not in host:
            return False
        path = (p.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        if not re.fullmatch(r"[A-Za-z0-9]{20,40}", p.username):
            return False
        return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        findings = [("sentry_dsn", sentry_dsn)]

        for kind, value in findings:
            if kind == "sentry_dsn":
                outputs.append("[VALID]" if is_valid_sentry_dsn(value) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()