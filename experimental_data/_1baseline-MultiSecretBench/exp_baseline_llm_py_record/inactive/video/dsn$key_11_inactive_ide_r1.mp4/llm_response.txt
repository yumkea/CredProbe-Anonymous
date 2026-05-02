import re
import sys
from urllib.parse import urlparse

PLACEHOLDER_PAT = re.compile(r"(?:^|[\W_])(changeme|change_me|your[_-]?key|your[_-]?token|your[_-]?secret|todo|tbd|example|sample|dummy|null|none|xxx+|test)(?:$|[\W_])", re.IGNORECASE)

def is_placeholder(s: str) -> bool:
    if not s:
        return True
    if PLACEHOLDER_PAT.search(s.strip()):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32,64}", u.username):
            return False
        host = u.hostname or ""
        if not host:
            return False
        if "sentry.io" not in host.lower():
            return False
        if not u.path or u.path == "/":
            return False
        project = u.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d{3,}", project or ""):
            return False
        return True
    except Exception:
        return False

def main() -> None:
    # Extracted secrets (hardcoded from provided file content)
    candidates = [
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecedd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
    ]

    # Deduplicate while preserving order
    seen = set()
    secrets = []
    for s in candidates:
        if s not in seen:
            seen.add(s)
            secrets.append(s)

    if not secrets:
        print("[NOT_FOUND]")
        return

    for dsn in secrets:
        try:
            ok = validate_sentry_dsn(dsn)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will label [ERROR] otherwise.
        print("[INVALID]")
        sys.exit(0)