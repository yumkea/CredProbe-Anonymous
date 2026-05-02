import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or not p.path:
            return False
        if "@" not in p.netloc:
            return False
        public_key, host = p.netloc.split("@", 1)
        if not public_key or not re.fullmatch(r"[A-Za-z0-9]+", public_key):
            return False
        if not host:
            return False
        if "sentry.io" not in host:
            return False
        project_id = p.path.strip("/")
        if not project_id.isdigit():
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    findings = [
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecedd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
    ]

    if not findings:
        print("[NOT_FOUND]")
    else:
        for dsn in findings:
            try:
                print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
            except Exception:
                print("[INVALID]")