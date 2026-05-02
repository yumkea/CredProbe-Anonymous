import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        if not p.path or p.path == "/":
            return False
        public_key, host = p.netloc.split("@", 1)
        if not public_key or len(public_key) < 8:
            return False
        project_id = p.path.strip("/")
        if not re.fullmatch(r"\d+", project_id):
            return False
        if "sentry.io" not in host:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []

        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        findings.append(is_valid_sentry_dsn(sentry_dsn))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")