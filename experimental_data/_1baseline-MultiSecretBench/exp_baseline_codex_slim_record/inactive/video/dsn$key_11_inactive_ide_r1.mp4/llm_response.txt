import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if len(p.username) < 8:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        if ".ingest." not in p.hostname and ".inges." not in p.hostname:
            return False
        path = p.path.strip("/")
        if not re.fullmatch(r"\d+", path or ""):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []
    dsn_candidates = [
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecedd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
    ]

    unique = []
    seen = set()
    for d in dsn_candidates:
        if d not in seen:
            seen.add(d)
            unique.append(d)

    for dsn in unique:
        findings.append("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")